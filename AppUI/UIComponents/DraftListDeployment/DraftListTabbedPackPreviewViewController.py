
from PySide6.QtWidgets import QMenu

from AppCore.Config import Configuration
from AppCore.DataSource.DraftList import DataSourceDraftListProtocol
from AppCore.DataSource.DraftList.Events import DraftPackUpdatedEvent
from AppCore.DataSource.ImageResourceDeployer.DataSourceImageResourceDeployerProtocol import (
    DataSourceImageResourceDeployerProtocol,
)
from AppCore.DataSource.ImageResourceDeployer.Events import (
    DataSourceImageResourceDeployerStateUpdatedEvent,
    ProductionCardResourcesLoadEvent,
)
from AppCore.ImageResourceProcessor.Events import LocalCardResourceFetchEvent
from AppCore.Models import DeploymentCardResource, LocalResourceDataSourceProviding
from AppCore.Observation.Events import (
    ConfigurationUpdatedEvent,
    LocalCardResourceSelectedFromDataSourceEvent,
)
from AppCore.Observation.ObservationTower import (
    TransmissionProtocol,
    TransmissionReceiverProtocol,
)
from AppCore.Service.WebSocket.WebSocketServiceProtocol import WebSocketServiceStatus
from AppUI.AppDependenciesInternalProviding import AppDependenciesInternalProviding
from AppUI.UIComponents.Misc.DeploymentDestinationSelectionViewController import (
    DeploymentDestinationSelectionViewController,
    DeploymentDestinationSelectionViewControllerDelegate,
)
from AppUI.UIComponents.Misc.EditableTabWidgetViewController import (
    EditableTabWidgetViewController,
    EditableTabWidgetViewControllerDelegate,
)
from R4UI import (
    HorizontalBoxLayout,
    PushButton,
    RActionMenuItem,
    RBoldLabel,
    RMenuListBuilder,
    RWidget,
    VerticalBoxLayout,
)

from .DraftListTablePackPreviewViewController import (
    DraftListTablePackPreviewViewController,
    DraftListTablePackPreviewViewControllerDelegate,
)


class DraftListTabbedPackPreviewViewControllerDraftListTablePackPreviewViewControllerDelegate(DraftListTablePackPreviewViewControllerDelegate):
    def __init__(self, pack_identifier: str):
        self._pack_identifier = pack_identifier

    @property
    def dlp_pack_identifier(self) -> str | None:
        return self._pack_identifier

    @property
    def dlp_is_presentation(self) -> bool:
        return False


class DraftListTabbedPackPreviewViewController(RWidget,
                                               TransmissionReceiverProtocol,
                                               DeploymentDestinationSelectionViewControllerDelegate,
                                               EditableTabWidgetViewControllerDelegate):
    def __init__(self,
                 app_dependencies_provider: AppDependenciesInternalProviding,
                 data_source_local_resource_provider: LocalResourceDataSourceProviding):
        super().__init__()
        self._app_dependencies_provider = app_dependencies_provider
        self._data_source_local_resource_provider = data_source_local_resource_provider
        self._websocket_service = app_dependencies_provider.websocket_service
        self._data_source_draft_list_provider = app_dependencies_provider.data_source_draft_list_provider
        self._configuration_manager = app_dependencies_provider.configuration_manager
        self._router = app_dependencies_provider.router
        # self._selected_tab = -1
        self._is_publishing = False
        self._setup_view()

        app_dependencies_provider.observation_tower.subscribe_multi(self, [DraftPackUpdatedEvent,
                                                                           LocalCardResourceFetchEvent,
                                                                           LocalCardResourceSelectedFromDataSourceEvent,
                                                                           ProductionCardResourcesLoadEvent,
                                                                           ConfigurationUpdatedEvent,
                                                                           DataSourceImageResourceDeployerStateUpdatedEvent])

        app_dependencies_provider.shortcut_action_coordinator.bind_add_card_to_draft_list(
            self._add_resource, self)

    @property
    def _data_source_image_resource_deployer(self) -> DataSourceImageResourceDeployerProtocol:
        return self._app_dependencies_provider.data_source_image_resource_deployer

    @property
    def _data_source_draft_list(self) -> DataSourceDraftListProtocol:
        return self._data_source_draft_list_provider.draft_list_data_source

    def _setup_view(self):
        self._dynamic_tab_widget = EditableTabWidgetViewController()
        self._dynamic_tab_widget.delegate = self

        self._add_card_button = PushButton(None, self._add_resource)

        self._deployment_destination_selection = DeploymentDestinationSelectionViewController(
            self._app_dependencies_provider)
        self._deployment_destination_selection.delegate = self
        self._reset_deployment_destination_selection()

        self._deployment_destination_configuration = HorizontalBoxLayout([
            RBoldLabel("Deployment Destination"),
            self._deployment_destination_selection,
        ])

        VerticalBoxLayout([
            self._dynamic_tab_widget,
            self._add_card_button,
            self._deployment_destination_configuration,
        ]).set_layout_to_widget(self)

        if self._data_source_draft_list.pack_list_count == 0:
            self._data_source_draft_list.create_new_pack()

        self._sync_ui()

    def _reset_deployment_destination_selection(self):
        destination_string = self._configuration.draft_list_add_card_deployment_destination
        self._deployment_destination_selection.set_selected_destination_from_string(
            destination_string)
        self._deployment_destination_selection.reset_deployment_destination_selection()

    # MARK: - EditableTabWidgetViewControllerDelegate
    @property
    def dtw_tab_count(self) -> int:
        return len(self._data_source_draft_list.draft_packs)

    def dtw_view_controller_for_index(self, index: int) -> RWidget:
        pack = self._data_source_draft_list.draft_packs[index]
        view_controller = DraftListTablePackPreviewViewController(self._app_dependencies_provider,
                                                                  self._data_source_local_resource_provider)
        delegate = DraftListTabbedPackPreviewViewControllerDraftListTablePackPreviewViewControllerDelegate(
            pack.pack_identifier)
        view_controller.delegate = delegate
        return view_controller

    def dtw_tab_name_for_index(self, index: int) -> str:
        pack = self._data_source_draft_list.draft_packs[index]
        return pack.pack_name

    def dtw_tab_add_tapped(self):
        self._data_source_draft_list.create_new_pack()

    def dtw_tab_context_menu(self, index: int) -> QMenu | None:
        def _prompt_rename_draft_list_pack(pack_index: int):
            pack_name, ok = self._router.prompt_text_input(
                'Rename', 'Enter pack name:')
            if ok:
                self._data_source_draft_list.update_pack_name(
                    pack_index, pack_name)

        def _delete_pack(pack_index: int):
            if self._router.prompt_accept("Delete Pack?", f"Are you sure you want to delete {self._data_source_draft_list.pack_name(pack_index)}"):
                self._data_source_draft_list.remove_pack(pack_index)

        return RMenuListBuilder() \
            .add_separator() \
            .add_actions([
                RActionMenuItem(
                    "Rename", lambda: _prompt_rename_draft_list_pack(index)),
                RActionMenuItem(
                    "Move left", lambda: self._data_source_draft_list.swap_pack_positions(index, index - 1)),
                RActionMenuItem(
                    "Move right", lambda: self._data_source_draft_list.swap_pack_positions(index, index + 1)),
                RActionMenuItem(
                    f"Delete - {self._data_source_draft_list.pack_name(index)}", lambda: _delete_pack(index)),
            ])

    # MARK: - DeploymentDestinationSelectionViewControllerDelegate
    def dds_deployment_destination_selection_changed(self, deployment_card_resource: DeploymentCardResource | None):
        new_config = self._configuration_manager.mutable_configuration()
        destination_string: str | None = None  # first option is null
        if deployment_card_resource is not None:
            destination_string = deployment_card_resource.production_resource.file_name_with_ext

        new_config.set_draft_list_add_card_deployment_destination(
            destination_string)
        self._configuration_manager.save_configuration(new_config)
        self._sync_ui()

    @property
    def _configuration(self) -> Configuration:
        return self._configuration_manager.configuration

    def _add_resource(self):
        # TODO: protect action when staging is enabled
        if self._is_publishing:
            return
        # print("got through!")
        self._is_publishing = True
        selected_pack = self._dynamic_tab_widget.selected_tab_index
        selected_resource = self._data_source_local_resource_provider.data_source.selected_local_resource
        if selected_resource is not None:
            try:
                self._data_source_draft_list.add_resource_to_pack(
                    selected_pack, selected_resource)
            except Exception as error:
                self._router.show_error(Exception(error))
        self._is_publishing = False

    def _sync_button(self):
        add_card_mode = self._configuration.draft_list_add_card_mode
        destination_string = self._configuration.draft_list_add_card_deployment_destination
        # TODO: move to view model?
        # TODO: refactor so this info is coming from the data source
        if self._websocket_service.state == WebSocketServiceStatus.IS_CLIENT:
            self._add_card_button.setText("Add Card to Host")
            self._add_card_button.setEnabled(True)

        elif add_card_mode == Configuration.Settings.DraftListAddCardMode.OFF or destination_string is None:
            self._add_card_button.setText("Add Card (Ctrl+D)")
            self._add_card_button.setEnabled(True)
        elif add_card_mode == Configuration.Settings.DraftListAddCardMode.STAGE:
            self._add_card_button.setText("Add Card and Stage (Ctrl+D)")
            self._add_card_button.setEnabled(True)
        elif add_card_mode == Configuration.Settings.DraftListAddCardMode.STAGE_AND_PUBLISH:
            self._add_card_button.setText("Add Card and Publish (Ctrl+D)")
            selected_resource = self._data_source_local_resource_provider.data_source.selected_local_resource
            self._add_card_button.setEnabled(
                selected_resource is not None and selected_resource.is_ready and not self._is_publishing)

    def _sync_ui(self):
        # self._sync_draft_list()
        self._dynamic_tab_widget.reload()
        self._sync_button()

        self._deployment_destination_configuration.setVisible(
            self._websocket_service.state != WebSocketServiceStatus.IS_CLIENT)

    # MARK: - TransmissionReceiverProtocol
    def handle_observation_tower_event(self, event: TransmissionProtocol) -> None:
        if type(event) is LocalCardResourceFetchEvent or type(event) is LocalCardResourceSelectedFromDataSourceEvent:
            if event.local_resource == self._data_source_local_resource_provider.data_source.selected_local_resource:
                self._sync_button()
        if type(event) is DraftPackUpdatedEvent or \
                type(event) is ConfigurationUpdatedEvent:
            self._sync_ui()
        if type(event) is DataSourceImageResourceDeployerStateUpdatedEvent:
            self._is_publishing = self._data_source_image_resource_deployer.is_publishing
            self._sync_ui()
        if type(event) is ProductionCardResourcesLoadEvent:
            self._reset_deployment_destination_selection()
