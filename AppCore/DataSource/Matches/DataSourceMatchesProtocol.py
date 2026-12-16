class DataSourceMatchesProtocol:
    def retrieve_matches_list(self):
        raise Exception

class DataSourceMatchesProviding:
    @property
    def data_source_matches(self) -> DataSourceMatchesProtocol:
        raise Exception