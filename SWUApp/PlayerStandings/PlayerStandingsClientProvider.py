from AppCore.DataSource.PlayerStandings.DataSourcePlayerStandingsProtocol import (
    DataSourcePlayerStandingsClientProtocol,
    DataSourcePlayerStandingsClientProviding,
)
from AppCore.Models import PlayerStanding
from AppUI.Configuration.AppUIConfiguration import AppUIConfiguration
from Libraries.MeleeGGAPI.MeleeGGAPI import MeleeGGAPI
from SWUApp.SWUAppDependenciesProviding import SWUAppDependenciesProviding
from SWUApp.MeleeGG.MeleeConfigState import MeleeConfigState

class PlayerStandingsClientProvider(DataSourcePlayerStandingsClientProviding,
                                    DataSourcePlayerStandingsClientProtocol):
    def __init__(self, swu_app_dependencies_provider: SWUAppDependenciesProviding):
        self._swu_app_dependencies_provider = swu_app_dependencies_provider

    @property
    def data_source_player_standing_client(self) -> DataSourcePlayerStandingsClientProtocol:
        return self

    @property
    def _state_config(self) -> MeleeConfigState:
        return self._swu_app_dependencies_provider.credentialed_melee_gg_client_provider.state_config

    @property
    def _credentialed_api(self) -> MeleeGGAPI:
        return self._swu_app_dependencies_provider.credentialed_melee_gg_client_provider.credentialed_api

    def retrieve_standings(self) -> list[PlayerStanding]:
        print("PlayerStandingsClientProvider.retrieve_standings")
        tournament_id = self._state_config.tournament_id
        if tournament_id is None:
            return []

        standing_count = 8

        saved_count = self._swu_app_dependencies_provider.configuration_manager.configuration.core_configuration.configuration_for_key(AppUIConfiguration.Keys.PLAYER_STANDINGS_COUNT)
        if saved_count is not None:
            standing_count = saved_count

        try:
            result: [PlayerStanding] = []
            retrieved_standings = self._credentialed_api.get_standing_list_current(tournament_id, MeleeGGAPI.Parameters(1, standing_count))
            players = retrieved_standings['Content']
            for row in players:
                
                first_name = ''
                last_name = ''
                if 'Team' in row and 'Players' in row['Team'] and len(row['Team']['Players']) > 0:
                    player_details = row['Team']['Players'][0]
                    first_name = player_details.get('FirstName', '')
                    last_name = player_details.get('LastName', '')

                deck_name = ''
                if 'Decklists' in row and len(row['Decklists']) > 0:
                        deck_name = row['Decklists'][0].get('DecklistName', '')

                player_standing = PlayerStanding(
                    rank=row.get('Rank'),
                    first_name=first_name,
                    last_name=last_name,
                    deck_name=deck_name,
                    game_wins=int(row.get('GameWins', '0')),
                    game_loses=int(row.get('GameLoses', '0')),
                    match_wins=int(row.get('MatchWins', '0')),
                    match_loses=int(row.get('MatchLoses', '0')),
                    ogw=float(
                        row.get('OpponentGameWinPercentage', '0')),
                    omw=float(
                        row.get('OpponentMatchWinPercentage', '0')),
                    pgw=float(row.get('TeamGameWinPercentage', '0'))
                )
                result.append(player_standing)
            return result
        except Exception as e:
            return []