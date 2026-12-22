from AppCore.Config import ConfigurationManager
from AppCore.CoreDependenciesInternalProviding import CoreDependenciesInternalProviding
from AppCore.DataSource.MatchesResourceDeployment import (
    DataSourceMatchesResourceDeployment,
    DataSourceMatchesResourceDeploymentProtocol,
    DataSourceMatchesResourceDeploymentProviding,
)
from AppCore.Observation import ObservationTower


class DataSourceMatchesResourceDeploymentProvider(DataSourceMatchesResourceDeploymentProviding):
    def __init__(self,
                 core_dependencies_internal_provider: CoreDependenciesInternalProviding,
                 data_source_client: DataSourceMatchesResourceDeploymentProtocol):
        self._data_source_matches = DataSourceMatchesResourceDeployment(
            core_dependencies_internal_provider, data_source_client)

    @property
    def data_source_matches(self) -> DataSourceMatchesResourceDeploymentProtocol:
        return self._data_source_matches
