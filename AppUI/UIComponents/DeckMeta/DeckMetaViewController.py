
from AppCore.Observation import TransmissionProtocol, TransmissionReceiverProtocol
from AppUI.AppDependenciesInternalProviding import AppDependenciesInternalProviding
from AppUI.Configuration.AppUIConfiguration import AppUIConfigurationManager
from AppUI.Models import PlayerStandingsListStyleSheet
from R4UI import (
    RWidget,
)


class DeckMetaViewController(RWidget, TransmissionReceiverProtocol):
    def __init__(self,
                 app_dependencies_provider: AppDependenciesInternalProviding):
        super().__init__()
        self._app_dependencies_provider = app_dependencies_provider
        self._data_source_player_standings_provider = app_dependencies_provider.data_source_player_standings_provider

        app_dependencies_provider.observation_tower.subscribe_multi(
            self, [])

        self._setup_view()
        self._app_dependencies_provider.data_source_deck_meta_provider.data_source_deck_meta.retrieve_deck_list_identifiers_ranked()


    @property
    def _stylesheet(self) -> PlayerStandingsListStyleSheet:
        return self._app_ui_configuration_manager.configuration.player_standings_list_styles

    @property
    def _app_ui_configuration_manager(self) -> AppUIConfigurationManager:
        return self._app_dependencies_provider.app_ui_configuration_manager

    def _setup_view(self):
        
        self._sync_ui()

    def _sync_ui(self):
        pass

    def handle_observation_tower_event(self, event: TransmissionProtocol) -> None:
        pass
