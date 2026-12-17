from AppCore.Config import ConfigurationManager
from AppCore.DataSource.Matches import (
    DataSourceMatches,
    DataSourceMatchesProtocol,
    DataSourceMatchesProtocol,
    DataSourceMatchesProviding,
)
from AppCore.Observation import ObservationTower


class DataSourceMatchesProvider(DataSourceMatchesProviding):
    def __init__(self,
                 configuration_manager: ConfigurationManager,
                 observation_tower: ObservationTower,
                 data_source_client: DataSourceMatchesProtocol):
        self._data_source_matches = DataSourceMatches(observation_tower, data_source_client)

    @property
    def data_source_matches(self) -> DataSourceMatchesProtocol:
        return self._data_source_matches
