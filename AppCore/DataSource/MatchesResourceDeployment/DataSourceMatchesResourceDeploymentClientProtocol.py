
from AppCore.DataSource.MatchesResourceDeployment.DataSourceMatchesResourceDeploymentProtocol import Match



class DataSourceMatchesResourceDeploymentClientProtocol:
    
    def matches_list_current(self, tournament_id: str) -> list[Match]:
        raise NotImplementedError