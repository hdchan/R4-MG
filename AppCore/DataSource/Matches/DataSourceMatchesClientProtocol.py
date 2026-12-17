from typing import Any
from AppCore.DataSource.Matches.DataSourceMatchesProtocol import Match

class DataSourceMatchesClientProtocol:

    def matches_list_current(self, tournament_id: str) -> list[Match]:
        raise Exception