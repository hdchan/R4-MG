
from PySide6.QtWidgets import QListWidget, QListWidgetItem

from AppCore.DataSource.Matches import DataSourceMatchesProtocol
from AppCore.DataSource.Matches.Events.MatchListUpdatedEvent import (
    MatchListUpdatedEvent,
)
from AppCore.Observation import TransmissionProtocol, TransmissionReceiverProtocol
from AppUI.AppDependenciesInternalProviding import AppDependenciesInternalProviding
from AppUI.Configuration.AppUIConfiguration import AppUIConfigurationManager
from AppUI.Models import PlayerStandingsListStyleSheet
from R4UI import RWidget, VerticalBoxLayout


class MatchesViewController(RWidget, TransmissionReceiverProtocol):
    def __init__(self,
                 app_dependencies_provider: AppDependenciesInternalProviding):
        super().__init__()
        self._app_dependencies_provider = app_dependencies_provider
        self._data_source_matches_provider = app_dependencies_provider.data_source_matches_provider

        app_dependencies_provider.observation_tower.subscribe_multi(
            self, [MatchListUpdatedEvent])

        self._setup_view()
        self._app_dependencies_provider.data_source_matches_provider.data_source_matches.retrieve_matches_list('498211')

    @property
    def _data_source_matches(self) -> DataSourceMatchesProtocol:
        return self._data_source_matches_provider.data_source_matches

    @property
    def _stylesheet(self) -> PlayerStandingsListStyleSheet:
        return self._app_ui_configuration_manager.configuration.player_standings_list_styles

    @property
    def _app_ui_configuration_manager(self) -> AppUIConfigurationManager:
        return self._app_dependencies_provider.app_ui_configuration_manager

    def _setup_view(self):
        self._match_list_table = QListWidget()
        self._match_list_table.itemClicked.connect(self.get_selection)
        VerticalBoxLayout([
            self._match_list_table
        ]).set_layout_to_widget(self)
        self._sync_ui()

    def get_selection(self):
        selected_indexes = self._match_list_table.selectedIndexes()
        if len(selected_indexes) > 0:
            index = selected_indexes[0].row()
            selected_match = self._data_source_matches.match_list[index]
            search_config = selected_match.player_1_search_config
            pass

    def _sync_ui(self):
        self._match_list_table.clear()
        matches = self._data_source_matches.match_list
        for m in matches:
            item = QListWidgetItem(m.match_description)
            self._match_list_table.addItem(item)

    def handle_observation_tower_event(self, event: TransmissionProtocol) -> None:
        if type(event) is MatchListUpdatedEvent:
            self._sync_ui()
