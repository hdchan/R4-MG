
from AppCore.DataSource.DataSourceCustomDirectorySearch import (
    CustomDirectorySearchDataSource,
    CustomDirectorySearchDataSourceDelegate,
)
from AppCore.DataSource.ImageResourceDeployer.Events import (
    ProductionCardResourcesLoadEvent,
)
from AppCore.DataSource.MatchesResourceDeployment.Events.MatchListUpdatedEvent import (
    MatchListUpdatedEvent,
)
from AppCore.Models import (
    DeploymentCardResource,
    LocalCardResource,
    SearchConfiguration,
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
)


class IndividualPreviewViewController(RWidget,
                                      CustomDirectorySearchDataSourceDelegate,
                                      DeploymentDestinationSelectionViewControllerDelegate,
                                      TransmissionReceiverProtocol):
    def __init__(self,
                 app_dependencies_provider: AppDependenciesInternalProviding,
                 index_path: [int]):
        super().__init__()
        self._app_dependencies_provider = app_dependencies_provider
        self._data_source_matches_resource_deployment_provider = app_dependencies_provider.data_source_matches_provider

        self._index_path = index_path

        self._data_source_image_resource_deployer = self._app_dependencies_provider.data_source_image_resource_deployer
        self._custom_dir_search_data_source = self._app_dependencies_provider.new_instance_custom_directory_search_data_source(
            self)
        self._configuration_manager = self._app_dependencies_provider.configuration_manager

        self._local_resource: LocalCardResource | None = None
        self._setup_view()

        app_dependencies_provider.observation_tower.subscribe_multi(
            self, [MatchListUpdatedEvent])

    def _setup_view(self):
        self._label = Label()
        self._image_preview = ImagePreviewViewController(
            self._app_dependencies_provider, can_post_process=False)
        self._deployment_destination_selection = DeploymentDestinationSelectionViewController(
            self._app_dependencies_provider)
        self._deployment_destination_selection.delegate = self
        self._reset_deployment_destination_selection()
        VerticalBoxLayout([
            self._label,
            self._image_preview,
            self._deployment_destination_selection
        ]).set_layout_to_widget(self)

    @property
    def _deployment_source_file_path(self) -> str | None:
        result = self._data_source_matches_resource_deployment_provider.data_source_matches.matches_deployment_configuration.match_resources[
            self._index_path[-3]].player_resources[self._index_path[-2]].deployment_source_file_paths[self._index_path[-1]]
        return result

    def _reset_deployment_destination_selection(self):
        destination_string = self._deployment_source_file_path
        self._deployment_destination_selection.set_selected_destination_from_string(
            destination_string)
        self._deployment_destination_selection.reset_deployment_destination_selection()

    def clear_image(self):
        self._label.set_text('')
        self._image_preview.clear_image()
        self._local_resource = None

    def stage_image(self):
        deployment_resource = self._deployment_destination_selection.selected_destination
        if deployment_resource and self._local_resource:
            self._data_source_image_resource_deployer.stage_resource(
                deployment_resource=deployment_resource, selected_resource=self._local_resource)

    def set_search_config(self, search_config: SearchConfiguration):
        self._label.set_text(search_config.card_name)
        self._custom_dir_search_data_source.search(search_config)

    # MARK: - CustomDirectorySearchDataSourceDelegate
    def ds_completed_search_with_result(self,
                                        ds: CustomDirectorySearchDataSource,
                                        search_configuration: SearchConfiguration,
                                        error: Exception | None) -> None:

        ds.select_card_resource_for_card_selection(0)

    def ds_did_retrieve_card_resource_for_card_selection(self,
                                                         ds: 'CustomDirectorySearchDataSource',
                                                         local_resource: LocalCardResource) -> None:
        self._image_preview.set_image(local_resource)
        self._local_resource = local_resource

    # MARK: - DeploymentDestinationSelectionViewControllerDelegate
    def dds_deployment_destination_selection_changed(self, deployment_card_resource: DeploymentCardResource | None):
        self._data_source_matches_resource_deployment_provider = self._app_dependencies_provider.data_source_matches_provider.data_source_matches.save_configuration(
            deployment_card_resource=deployment_card_resource, index_path=self._index_path)

    def handle_observation_tower_event(self, event: TransmissionProtocol) -> None:
        if type(event) is ProductionCardResourcesLoadEvent:
            self._reset_deployment_destination_selection()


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
        self._image_previews: list[IndividualPreviewViewController] = [
        ]
        for i, p in enumerate(self._player_resource_deployment_map.deployment_source_file_paths):
            self._image_previews.append(IndividualPreviewViewController(self._app_dependencies_provider,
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

        VerticalBoxLayout(self._player_views).set_layout_to_widget(self)
