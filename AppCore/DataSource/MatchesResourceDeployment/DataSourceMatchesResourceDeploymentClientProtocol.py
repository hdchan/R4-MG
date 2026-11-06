
from AppCore.DataSource.MatchesResourceDeployment.DataSourceMatchesResourceDeploymentProtocol import (
    Match,
)
from AppCore.Models import SearchConfiguration


class DataSourceMatchesResourceDeploymentClientProtocol:
    
    def mrdc_matches_list_current(self) -> list[Match]:
        raise NotImplementedError

    def mrdc_will_process_search_config(self, search_configuration: SearchConfiguration) -> SearchConfiguration:
        return search_configuration