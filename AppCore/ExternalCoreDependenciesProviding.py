from AppCore.DataSource import (
    DataSourceCardSearchClientProviding,
    DataSourceLocallyManagedSets,
)
from AppCore.DataSource.DataSourceLocallyManagedSets import (
    DataSourceLocallyManagedSetsClientProtocol,
)
from AppCore.DataSource.DeckMeta import DataSourceDeckMetaClientProtocol
from AppCore.DataSource.MatchesResourceDeployment import (
    DataSourceMatchesResourceDeploymentClientProtocol,
)
from AppCore.DataSource.PlayerStandings.DataSourcePlayerStandingsProtocol import (
    DataSourcePlayerStandingsClientProviding,
)


class ExternalCoreDependenciesProviding:

    @property
    def locally_managed_sets_client(self) -> DataSourceLocallyManagedSetsClientProtocol:
        raise NotImplementedError

    # MARK: - Player Standings
    @property
    def player_standings_data_source_client_provider(self) -> DataSourcePlayerStandingsClientProviding:
        raise NotImplementedError

    def data_source_card_search_client_provider(self,
                                                local_managed_sets_data_source: DataSourceLocallyManagedSets) -> DataSourceCardSearchClientProviding:
        raise NotImplementedError

    @property
    def data_source_deck_meta_client(self) -> DataSourceDeckMetaClientProtocol:
        raise NotImplementedError

    @property
    def data_source_matches_client(self) -> DataSourceMatchesResourceDeploymentClientProtocol:
        raise NotImplementedError
