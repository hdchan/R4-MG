from typing import Any

from AppCore.DataSource.DeckMeta.DataSourceDeckMetaClientProtocol import (
    DataSourceDeckMetaClientProtocol,
)
from AppCore.DataSource.Matches.DataSourceMatchesClientProtocol import (
    DataSourceMatchesClientProtocol,
)
from AppCore.DataSource.Matches.DataSourceMatchesProtocol import Match
from AppCore.Models import SearchConfiguration
from Libraries.MeleeGGAPI.MeleeGGAPI import MeleeGGAPI
from SWUApp.Models import SWUCardSearchConfiguration
from SWUApp.Models.CardType import CardType
from SWUApp.SWUAppDependenciesProviding import SWUAppDependenciesProviding


class MeleeMatch(Match):
    def __init__(self, json):
        self._json = json

    @property
    def table(self) -> str | None:
        return self._json['TableNumber']

    def __lt__(self, other):
        if self.table is None:
            return True
        return self.table < other.table

    

    @property
    def match_description(self) -> str:
        competitors = self._json['Competitors']
        result = competitors[0]['Team']['Players'][0]['DisplayName']
        if len(competitors) > 1:
            comp_2 = competitors[1]['Team']['Players'][0]['DisplayName']
            result = f"{result} vs {comp_2}"
        table = '-'
        if self.table is not None:
            table = self.table
        result = f"Table {table}: {result}"
        return result

    @property
    def player_1_search_config(self) -> list[SearchConfiguration]:
        return self._search_config_for_player(0)

    @property
    def player_2_search_config(self) -> list[SearchConfiguration]:
        return self._search_config_for_player(1)

    def _search_config_for_player(self, player_number: int):
        competitors = self._json['Competitors']

        if player_number >= len(competitors):
            return []

        deck_lists = competitors[player_number]['Decklists']

        if len(deck_lists) == 0:
            return []

        decklist_strings = competitors[player_number]['Decklists'][0]['DecklistName'].split(' - ')
        
        leader_strings = decklist_strings[0].split(', ')
        leader = SWUCardSearchConfiguration()
        leader.card_name = leader_strings[0]
        leader.subtitle = leader_strings[1]
        leader.card_type = CardType.LEADER

        base = SWUCardSearchConfiguration()
        base.card_name = decklist_strings[1]
        base.card_type = CardType.BASE

        return [
            leader,
            base
        ]

class MeleeGGClient(DataSourceDeckMetaClientProtocol, DataSourceMatchesClientProtocol):
    def __init__(self, swu_app_dependencies_provider: SWUAppDependenciesProviding):
        self._swu_app_dependencies_provider = swu_app_dependencies_provider
        self._api = MeleeGGAPI()

    @property
    def _configuration_manager(self):
        return self._swu_app_dependencies_provider.configuration_manager

    @property
    def _credentialed_api(self) -> MeleeGGAPI:
        # TODO: refactor so keys are static variables that can be referenced
        client_id = self._configuration_manager.configuration.core_configuration.configuration_for_key('melee_gg_client_id')
        client_secret = self._configuration_manager.configuration.core_configuration.configuration_for_key('melee_gg_client_secret')
        self._api.set_credentials(client_id=client_id, client_secret=client_secret)
        return self._api

    def deck_list_identifiers_ranked(self) -> list[str]:
        result = self._credentialed_api.get_decklist_list(1)
        return ['hi']

    def deck_details(self, identifier: str) -> dict[str, Any]:
        return {}

    def matches_list_current(self, tournament_id: str) -> list[Match]:
        try:
            page = 1
            result: list[MeleeMatch] = []
            while True:
                response = self._credentialed_api.get_match_list_current(tournament_id, MeleeGGAPI.Parameters(page, 250))
                content = response['Content']
                page += 1
                result += [MeleeMatch(x) for x in content]
                if response['HasMore'] is False:
                    break
            sorted_result = sorted(result)
            return sorted_result
        except Exception as e:
            return []
