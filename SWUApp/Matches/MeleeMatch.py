
from AppCore.DataSource.MatchesResourceDeployment.DataSourceMatchesResourceDeploymentProtocol import (
    Competitor,
    Match,
)
from AppCore.Models import SearchConfiguration
from SWUApp.Models import SWUCardSearchConfiguration
from SWUApp.Models.CardType import CardType


class MeleeCompetitor(Competitor):
    def __init__(self, json):
        self._json = json

    @property
    def name(self) -> str:
        result = self._json['Team']['Players'][0]['DisplayName']
        return result

    @property
    def competitor_description(self) -> str:
        result = f'{self.name}'
        deck_list_name = self._deck_list_name
        if deck_list_name:
            result = f'{result}: {deck_list_name}'
        return result

    @property
    def _deck_list_name(self) -> str | None:
        deck_lists = self._json['Decklists']

        if len(deck_lists) == 0:
            return None

        return self._json['Decklists'][0]['DecklistName']

    @property
    def search_config(self) -> list[SearchConfiguration]:
        deck_list_name = self._deck_list_name
        if deck_list_name is None:
            return []

        decklist_strings = deck_list_name.split(
            ' - ')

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

    @property
    def round_name(self) -> str | None:
        return self._json['RoundName']

    def __lt__(self, other):
        if self.table is None:
            return True
        return self.table < other.table

    @property
    def match_detailed_description(self) -> str:
        competitors = ' \nVS\n '.join(
            [x.competitor_description for x in self._competitors])
        table = '-'
        if self.table is not None:
            table = self.table
        round_name = '-'
        if self.round_name:
            round_name = self.round_name
        result = f"Round {round_name} | Table {table}\n\n{competitors}"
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
