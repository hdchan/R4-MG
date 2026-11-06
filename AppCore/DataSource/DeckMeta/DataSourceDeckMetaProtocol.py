class DataSourceDeckMetaProtocol:
    def retrieve_deck_list_identifiers_ranked(self):
        raise NotImplementedError

    def retrieve_deck_details(self, identifier: str):
        raise NotImplementedError

class DataSourceDeckMetaProviding:
    @property
    def data_source_deck_meta(self) -> DataSourceDeckMetaProtocol:
        raise NotImplementedError