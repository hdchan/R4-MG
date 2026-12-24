
from PySide6.QtWidgets import QListWidget, QListWidgetItem, QMenu

from AppCore.DataSource.MatchesResourceDeployment import (
    DataSourceMatchesResourceDeploymentProtocol,
)
from AppCore.DataSource.MatchesResourceDeployment.Events.MatchListUpdatedEvent import (
    MatchListUpdatedEvent,
)
from AppCore.Observation import TransmissionProtocol, TransmissionReceiverProtocol
from AppUI.AppDependenciesInternalProviding import AppDependenciesInternalProviding
from AppUI.Configuration.AppUIConfiguration import AppUIConfigurationManager
from AppUI.UIComponents.Misc.EditableTabWidgetViewController import (
    EditableTabWidgetViewController,
    EditableTabWidgetViewControllerDelegate,
)
from AppUI.UIComponents.Misc.FileSelectorSettingsViewController import (
    FileSelectorSettingsViewController,
)
from R4UI import (
    HorizontalBoxLayout,
    LineEditText,
    PushButton,
    RActionMenuItem,
    RHorizontalExpandingSpacerWidget,
    RMenuListBuilder,
    RVerticallyExpandingSpacerWidget,
    RWidget,
    VerticalBoxLayout,
    HorizontalSplitterWidget,
    VerticalLayoutWidget
)

from .MatchResourceDeploymentViewController import MatchResourceDeploymentViewController
from .MatchResourcePreviewViewController import MatchResourcePreviewViewController


class MatchesResourceDeploymentViewController(RWidget,
                                              EditableTabWidgetViewControllerDelegate,
                                              TransmissionReceiverProtocol):
    def __init__(self,
                 app_dependencies_provider: AppDependenciesInternalProviding):
        super().__init__()
        self._app_dependencies_provider = app_dependencies_provider
        self._data_source_matches_resource_deployment_provider = app_dependencies_provider.data_source_matches_provider
        self._router = app_dependencies_provider.router

        app_dependencies_provider.observation_tower.subscribe_multi(
            self, [MatchListUpdatedEvent])

        self._setup_view()

    @property
    def _data_source_matches_resource_deployment(self) -> DataSourceMatchesResourceDeploymentProtocol:
        return self._data_source_matches_resource_deployment_provider.data_source_matches

    @property
    def _app_ui_configuration_manager(self) -> AppUIConfigurationManager:
        return self._app_dependencies_provider.app_ui_configuration_manager

    def _setup_view(self):
        self._match_list_table = QListWidget()
        self._match_list_table.itemClicked.connect(self._set_selection)

        self._line_edit_tournament_id = LineEditText(
            placeholder_text="Tournament ID")

        self._editable_tab_widget = EditableTabWidgetViewController()
        self._editable_tab_widget.delegate = self

        self._match_preview_view = MatchResourcePreviewViewController()

        match_search_view = VerticalLayoutWidget([
            self._match_preview_view,
            self._match_list_table,
            HorizontalBoxLayout([
                self._line_edit_tournament_id,
                PushButton("Retrieve current round",
                            self._retrieve_current_round),
                RHorizontalExpandingSpacerWidget()
            ]),
        ])

        deployment_view = VerticalLayoutWidget([
            self._editable_tab_widget,
            HorizontalBoxLayout([
                PushButton("Swap player position",
                            self._swap_selection),
                PushButton("Stage", self._stage),
                PushButton("Publish", self._publish)
            ])
        ])

        configuration_view = VerticalLayoutWidget([
            FileSelectorSettingsViewController(
                self._app_dependencies_provider, "matches_card_to_custom_asset_mapper_file", "CSV (*.csv)"),
            RVerticallyExpandingSpacerWidget()
        ])


        self._splitter_widget = HorizontalSplitterWidget([
            match_search_view,
            deployment_view,
            configuration_view
        ]).set_layout_to_widget(self)

        self._splitter_widget.set_sizes([300, 600, 200])
        self._splitter_widget.set_stretch_factor(0, 1)  # prevent search pane from stretching
        self._splitter_widget.set_stretch_factor(1, 2)  # allow deployment list to stretch
        self._splitter_widget.set_stretch_factor(2, 1)  


        self._sync_ui()

    def _retrieve_current_round(self):
        self._app_dependencies_provider.data_source_matches_provider.data_source_matches.retrieve_matches_list(
            self._line_edit_tournament_id.text())

    def _stage(self):
        selected_resource = self._match_preview_view.selected_match_resources
        if selected_resource:
            selected_match_resource_index = self._editable_tab_widget.selected_tab_index
            self._data_source_matches_resource_deployment.stage_match_resource(selected_resource, selected_match_resource_index)

    def _publish(self):
        pass

    def _swap_selection(self):
        self.__set_selection(reversed=True)

    def _set_selection(self):
        self.__set_selection(reversed=False)

    def __set_selection(self, reversed: bool):
        selected_indexes = self._match_list_table.selectedIndexes()

        if len(selected_indexes) > 0:
            index = selected_indexes[0].row()
            selected_match = self._data_source_matches_resource_deployment.match_list[index]
            self._match_preview_view.set_selected_match(selected_match)
            # if reversed:
            #     selected_match_competitors.reverse()
            # self._player_1_cards_view.set_competitor_detail(
            #     selected_match_competitors[0])
            # self._match_preview_label

    def _sync_ui(self):
        self._sync_match_list()
        self._editable_tab_widget.reload()

    def _sync_match_list(self):
        self._match_list_table.clear()
        matches = self._data_source_matches_resource_deployment.match_list
        for m in matches:
            item = QListWidgetItem(m.match_description)
            self._match_list_table.addItem(item)

    # MARK: - EditableTabWidgetViewControllerDelegate
    @property
    def dtw_tab_count(self) -> int:
        return len(self._data_source_matches_resource_deployment.matches_deployment_configuration.match_resources)

    def dtw_view_controller_for_index(self, index: int) -> RWidget:
        match_view = MatchResourceDeploymentViewController(
            self._app_dependencies_provider, index_path=[index])
        return match_view

    def dtw_tab_name_for_index(self, index: int) -> str:
        return f"Match {index + 1}"

    def dtw_tab_add_tapped(self):
        self._data_source_matches_resource_deployment.add_new_match_configuration()
        self._editable_tab_widget.reload()

    def dtw_tab_context_menu(self, index: int) -> QMenu | None:
        def _delete_pack(pack_index: int):
            if self._router.prompt_accept("Delete match deployment configuration?", "Are you sure you want to delete this configuration?"):
                self._data_source_matches_resource_deployment.delete_match_configuration(pack_index)
                self._editable_tab_widget.reload()

        return RMenuListBuilder() \
            .add_separator() \
            .add_actions([
                RActionMenuItem(
                    f"Delete match {index + 1} configuration", lambda: _delete_pack(index)),
            ])


    def handle_observation_tower_event(self, event: TransmissionProtocol) -> None:
        if type(event) is MatchListUpdatedEvent:
            self._sync_ui()
