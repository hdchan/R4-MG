
from AppCore.Models import SearchConfiguration

class Competitor:
    @property
    def name(self) -> str:
        raise Exception
    
    @property
    def search_config(self) -> list[SearchConfiguration]:
        raise Exception

class Match:
    def __init__(self):
        pass
    
    @property
    def table(self) -> str | None:
        raise Exception

    @property
    def match_description(self) -> str:
        raise Exception

    @property
    def competitors(self) -> list[Competitor]:
        raise Exception

class DataSourceMatchesProtocol:
    @property 
    def match_list(self) -> list[Match]:
        return []

    def retrieve_matches_list(self, tournament_id: str):
        raise Exception

class DataSourceMatchesProviding:
    @property
    def data_source_matches(self) -> DataSourceMatchesProtocol:
        raise Exception