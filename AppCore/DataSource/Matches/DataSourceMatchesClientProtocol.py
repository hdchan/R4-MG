from typing import Any


class DataSourceMatchesClientProtocol:

    def matches_list_current(self, tournament_id: str) -> list[Any]:
        raise Exception