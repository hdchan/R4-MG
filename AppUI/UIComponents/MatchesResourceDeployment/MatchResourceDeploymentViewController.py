

from AppCore.DataSource.ImageResourceDeployer.Events import (
    DataSourceImageResourceDeployerStateUpdatedEvent, PublishStagedCardResourcesEvent, ProductionCardResourcesLoadEvent
)
from AppCore.Models import (
    DeploymentCardResource,
)
from AppCore.Observation import TransmissionProtocol, TransmissionReceiverProtocol
from AppUI.AppDependenciesInternalProviding import AppDependenciesInternalProviding
from AppUI.UIComponents.ImagePreview.ImagePreviewViewController import (
    ImagePreviewViewController,
)
from AppUI.UIComponents.Misc.DeploymentDestinationSelectionViewController import (
    DeploymentDestinationSelectionViewController,
    DeploymentDestinationSelectionViewControllerDelegate,
)
from R4UI import (
    HorizontalBoxLayout,
    Label,
    RWidget,
    VerticalBoxLayout,
    RVerticallyExpandingSpacerWidget
)
from AppCore.DataSource.MatchesResourceDeployment import DataSourceMatchesResourceDeploymentProviding, DataSourceMatchesResourceDeploymentProtocol


class DeploymentImagePreviewViewController(RWidget,
                                           DeploymentDestinationSelectionViewControllerDelegate,
                                           TransmissionReceiverProtocol):
    def __init__(self,
                 app_dependencies_provider: AppDependenciesInternalProviding,
                 index_path: [int]):
        super().__init__()
        self._app_dependencies_provider = app_dependencies_provider
        self._data_source_matches_resource_deployment_provider = app_dependencies_provider.data_source_matches_provider
        self._index_path = index_path

        self._setup_view()

        app_dependencies_provider.observation_tower.subscribe_multi(
            self, [
                ProductionCardResourcesLoadEvent,
                DataSourceImageResourceDeployerStateUpdatedEvent,
                PublishStagedCardResourcesEvent
            ])

    def _setup_view(self):
        self._image_preview = ImagePreviewViewController(
            self._app_dependencies_provider, can_post_process=False)
        self._deployment_destination_selection = DeploymentDestinationSelectionViewController(
            self._app_dependencies_provider)
        self._deployment_destination_selection.delegate = self

        VerticalBoxLayout([
            self._image_preview,
            self._deployment_destination_selection
        ]).set_layout_to_widget(self)

        self._sync_ui()

    @property
    def _data_source_matches_resource_deployment(self) -> DataSourceMatchesResourceDeploymentProtocol:
        return self._data_source_matches_resource_deployment_provider.data_source_matches

    @property
    def _deployment_source_file_path(self) -> str | None:
        return self._data_source_matches_resource_deployment.deployment_string_for_index_path(self._index_path)

    def _reset_deployment_destination_selection(self):
        destination_string = self._deployment_source_file_path
        self._deployment_destination_selection.set_selected_destination_from_string(
            destination_string)
        self._deployment_destination_selection.reset_deployment_destination_selection()

    def _sync_image_preview_and_label(self):
        deployment_resource = self._data_source_matches_resource_deployment.deployment_resource_for_index_path(
            self._index_path)
        if deployment_resource is None:
            return
        staged_resource = deployment_resource.staged_resource
        if staged_resource is not None:
            self._image_preview.set_image(staged_resource)
        else:
            self._image_preview.clear_image()


    def _sync_ui(self):
        self._reset_deployment_destination_selection()
        self._sync_image_preview_and_label()

    # MARK: - DeploymentDestinationSelectionViewControllerDelegate
    def dds_deployment_destination_selection_changed(self, deployment_card_resource: DeploymentCardResource | None):
        self._data_source_matches_resource_deployment.save_deployment_configuration(
            deployment_card_resource=deployment_card_resource, index_path=self._index_path)
        self._sync_ui()

    def handle_observation_tower_event(self, event: TransmissionProtocol) -> None:
        if type(event) is DataSourceImageResourceDeployerStateUpdatedEvent or type(event) is ProductionCardResourcesLoadEvent or type(event) is PublishStagedCardResourcesEvent:
            self._sync_ui()


class PlayerCardsViewController(RWidget):

    def __init__(self,
                 app_dependencies_provider: AppDependenciesInternalProviding,
                 index_path: [int]):
        super().__init__()
        self._app_dependencies_provider = app_dependencies_provider
        self._data_source_matches_resource_deployment_provider = app_dependencies_provider.data_source_matches_provider
        self._player_resource_deployment_map = self._data_source_matches_resource_deployment_provider.data_source_matches.matches_deployment_configuration.match_resources[
            index_path[-2]].player_resources[-1]
        self._index_path = index_path
        self._setup_view()

    def _setup_view(self):
        self._image_previews: list[DeploymentImagePreviewViewController] = [
        ]
        for i, p in enumerate(self._player_resource_deployment_map.deployment_source_file_paths):
            self._image_previews.append(DeploymentImagePreviewViewController(self._app_dependencies_provider,
                                                                             index_path=self._index_path + [i]))

        self._player_label = Label()
        VerticalBoxLayout([
            self._player_label,
            HorizontalBoxLayout(self._image_previews)
        ]).set_layout_to_widget(self)

        self._sync_ui()

    def _sync_ui(self):
        pass


class MatchResourceDeploymentViewController(RWidget):
    def __init__(self,
                 app_dependencies_provider: AppDependenciesInternalProviding,
                 index_path: [int]):
        super().__init__()
        self._app_dependencies_provider = app_dependencies_provider
        self._data_source_matches_resource_deployment_provider = app_dependencies_provider.data_source_matches_provider
        self._match_resource_deployment_map = self._data_source_matches_resource_deployment_provider.data_source_matches.matches_deployment_configuration.match_resources[
            index_path[-1]]
        self._index_path = index_path
        self._setup_view()

    def _setup_view(self):
        self._player_views: [PlayerCardsViewController] = []
        for i, p in enumerate(self._match_resource_deployment_map.player_resources):
            self._player_views.append(PlayerCardsViewController(
                self._app_dependencies_provider, index_path=self._index_path + [i]))
        VerticalBoxLayout([
            HorizontalBoxLayout(self._player_views),
            RVerticallyExpandingSpacerWidget()
        ]).set_layout_to_widget(self)
