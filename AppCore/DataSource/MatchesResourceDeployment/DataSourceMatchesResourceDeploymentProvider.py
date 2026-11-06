
from AppCore.CoreDependenciesInternalProviding import CoreDependenciesInternalProviding
from AppCore.DataSource.MatchesResourceDeployment import (
    DataSourceMatchesResourceDeployment,
    DataSourceMatchesResourceDeploymentClientProtocol,
    DataSourceMatchesResourceDeploymentProtocol,
    DataSourceMatchesResourceDeploymentProviding,
)


class DataSourceMatchesResourceDeploymentProvider(DataSourceMatchesResourceDeploymentProviding):
    def __init__(self,
                 core_dependencies_internal_provider: CoreDependenciesInternalProviding,
                 data_source_client: DataSourceMatchesResourceDeploymentClientProtocol):
        self._data_source_matches = DataSourceMatchesResourceDeployment(
            core_dependencies_internal_provider,
            data_source_client)

    @property
    def data_source_matches(self) -> DataSourceMatchesResourceDeploymentProtocol:
        return self._data_source_matches
