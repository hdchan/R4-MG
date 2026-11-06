from AppCore.DataSource.PlayerStandings.DataSourcePlayerStandingsProtocol import (
    DataSourcePlayerStandingsProtocol,
)
from AppUI.AppDependenciesInternalProviding import AppDependenciesInternalProviding
from AppUI.UIComponents.Base import AppWindow
from R4UI import LineEditText, PushButton, RWidget, VerticalBoxLayout
from SWUApp.MeleeGG.MeleeConfigState import MeleeConfigState
from SWUApp.SWUAppDependenciesProviding import SWUAppDependenciesProviding


class MeleeGGControlCenterViewController(RWidget):
    def __init__(self, swu_app_dependencies_provider: SWUAppDependenciesProviding):
        super().__init__()
        self._swu_app_dependencies_provider = swu_app_dependencies_provider
        self._setup_view()

    @property
    def _state_config(self) -> MeleeConfigState:
        return self._swu_app_dependencies_provider.credentialed_melee_gg_client_provider.state_config

    @property
    def _data_source_player_standings(self) -> DataSourcePlayerStandingsProtocol:
        return self._swu_app_dependencies_provider.data_source_player_standings_provider.data_source_player_standing

    def _setup_view(self):
        VerticalBoxLayout([
            LineEditText(triggered_fn=self._set_tournament_id,placeholder_text="Tournament ID"),
            PushButton("Retrieve standings", self._retrieve_standings)
        ]).set_layout_to_widget(self)

    def _retrieve_standings(self):
        self._data_source_player_standings.reload()

    def _set_tournament_id(self, text: str):
        self._state_config.tournament_id = text