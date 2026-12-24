from typing import Any

from AppCore.DataSource.DeckMeta.DataSourceDeckMetaClientProtocol import (
    DataSourceDeckMetaClientProtocol,
)
from AppCore.DataSource.MatchesResourceDeployment.DataSourceMatchesResourceDeploymentClientProtocol import (
    DataSourceMatchesResourceDeploymentClientProtocol,
)
from AppCore.DataSource.MatchesResourceDeployment.DataSourceMatchesResourceDeploymentProtocol import Match, Competitor
from AppCore.Models import SearchConfiguration
from Libraries.MeleeGGAPI.MeleeGGAPI import MeleeGGAPI
from SWUApp.Models import SWUCardSearchConfiguration
from SWUApp.Models.CardType import CardType
from SWUApp.SWUAppDependenciesProviding import SWUAppDependenciesProviding

class MeleeCompetitor(Competitor):
    def __init__(self, json):
        self._json = json

    @property
    def name(self) -> str:
        result = self._json['Team']['Players'][0]['DisplayName']
        return result
    
    @property
    def search_config(self) -> list[SearchConfiguration]:
        deck_lists = self._json['Decklists']

        if len(deck_lists) == 0:
            return []

        decklist_strings = self._json['Decklists'][0]['DecklistName'].split(' - ')
        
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

class MeleeMatch(Match):

    def __init__(self, json):
        self._json = json
        competitors = self._json['Competitors']
        self._competitors = [MeleeCompetitor(x) for x in competitors]

    @property
    def table(self) -> str | None:
        return self._json['TableNumber']

    def __lt__(self, other):
        if self.table is None:
            return True
        return self.table < other.table

    @property
    def match_detailed_description(self) -> str:
        competitors = ' \n\nvs\n\n '.join([x.name for x in self._competitors])
        table = '-'
        if self.table is not None:
            table = self.table
        result = f"Table {table}: {competitors}"
        return result

    @property
    def match_description(self) -> str:
        competitors = ' vs '.join([x.name for x in self._competitors])
        table = '-'
        if self.table is not None:
            table = self.table
        result = f"Table {table}: {competitors}"
        return result

    @property
    def competitors(self) -> list[Competitor]:
        return self._competitors

class MeleeGGClient(DataSourceDeckMetaClientProtocol, DataSourceMatchesResourceDeploymentClientProtocol):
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
