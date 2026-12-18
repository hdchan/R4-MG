
from PySide6.QtWidgets import QListWidget, QListWidgetItem

from AppCore.DataSource.Matches import DataSourceMatchesProtocol
from AppCore.DataSource.Matches.Events.MatchListUpdatedEvent import (
    MatchListUpdatedEvent,
)
from AppCore.Models import SearchConfiguration
from AppCore.Observation import TransmissionProtocol, TransmissionReceiverProtocol
from AppUI.AppDependenciesInternalProviding import AppDependenciesInternalProviding
from AppUI.Configuration.AppUIConfiguration import AppUIConfigurationManager
from AppUI.Models import PlayerStandingsListStyleSheet
from AppUI.UIComponents.ImagePreview.ImagePreviewViewController import (
    ImagePreviewViewController,
)
from R4UI import (
    HorizontalBoxLayout,
    LineEditText,
    PushButton,
    RHorizontalExpandingSpacerWidget,
    RWidget,
    VerticalBoxLayout,
)


class PlayerCardsViewController(RWidget):
    def __init__(self, app_dependencies_provider: AppDependenciesInternalProviding):
        super().__init__()
        self._app_dependencies_provider = app_dependencies_provider
        self._setup_view()

    def _setup_view(self):
        self._first_card_preview = ImagePreviewViewController(self._app_dependencies_provider, False)
        self._second_card_preview = ImagePreviewViewController(self._app_dependencies_provider, False)
        HorizontalBoxLayout([
            self._first_card_preview,
            self._second_card_preview
        ]).set_layout_to_widget(self)

        self._sync_ui()

    def set_search_config(self, searches: list[SearchConfiguration]):
        pass

    def _sync_ui(self):
        pass

class MatchesViewController(RWidget, TransmissionReceiverProtocol):
    def __init__(self,
                 app_dependencies_provider: AppDependenciesInternalProviding):
        super().__init__()
        self._app_dependencies_provider = app_dependencies_provider
        self._data_source_matches_provider = app_dependencies_provider.data_source_matches_provider

        app_dependencies_provider.observation_tower.subscribe_multi(
            self, [MatchListUpdatedEvent])

        self._setup_view()
        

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

        self._line_edit_tournament_id = LineEditText(placeholder_text="Tournament ID")

        self._player_1_cards_view = PlayerCardsViewController(self._app_dependencies_provider)
        self._player_2_cards_view = PlayerCardsViewController(self._app_dependencies_provider)

        HorizontalBoxLayout([
            VerticalBoxLayout([
                HorizontalBoxLayout([
                    self._line_edit_tournament_id,
                    PushButton("Retrieve current round", self._retrieve_current_round),
                    RHorizontalExpandingSpacerWidget()
                ]),
                self._match_list_table
            ]),
            VerticalBoxLayout([
                self._player_1_cards_view,
                self._player_2_cards_view
            ])
        ]).set_layout_to_widget(self)
        self._sync_ui()

    def _retrieve_current_round(self):
        self._app_dependencies_provider.data_source_matches_provider.data_source_matches.retrieve_matches_list(self._line_edit_tournament_id.text())

    def get_selection(self):
        selected_indexes = self._match_list_table.selectedIndexes()
        if len(selected_indexes) > 0:
            index = selected_indexes[0].row()
            selected_match = self._data_source_matches.match_list[index]
            player_1_search_config = selected_match.player_1_search_config
            player_2_search_config = selected_match.player_2_search_config

            self._player_1_cards_view.set_search_config(player_1_search_config)
            self._player_2_cards_view.set_search_config(player_2_search_config)

    def _sync_ui(self):
        self._match_list_table.clear()
        matches = self._data_source_matches.match_list
        for m in matches:
            item = QListWidgetItem(m.match_description)
            self._match_list_table.addItem(item)

    def handle_observation_tower_event(self, event: TransmissionProtocol) -> None:
        if type(event) is MatchListUpdatedEvent:
            self._sync_ui()
