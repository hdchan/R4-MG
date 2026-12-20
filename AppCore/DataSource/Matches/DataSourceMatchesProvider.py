from AppCore.Config import ConfigurationManager
from AppCore.DataSource.Matches import (
    DataSourceMatches,
    DataSourceMatchesProtocol,
    DataSourceMatchesProviding,
)
from AppCore.Observation import ObservationTower
from AppCore.CoreDependenciesInternalProviding import CoreDependenciesInternalProviding

class DataSourceMatchesProvider(DataSourceMatchesProviding):
    def __init__(self,
                 core_dependencies_internal_provider: CoreDependenciesInternalProviding,
                 data_source_client: DataSourceMatchesProtocol):
        self._data_source_matches = DataSourceMatches(
            core_dependencies_internal_provider, data_source_client)

    @property
    def data_source_matches(self) -> DataSourceMatchesProtocol:
        return self._data_source_matches
