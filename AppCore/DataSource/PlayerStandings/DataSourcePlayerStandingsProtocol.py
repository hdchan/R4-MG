from AppCore.Models import PlayerStanding


class DataSourcePlayerStandingsProtocol:
    @property
    def standings(self) -> list[PlayerStanding]:
        raise NotImplementedError


class DataSourcePlayerStandingsProviding:
    @property
    def data_source_player_standing(self) -> DataSourcePlayerStandingsProtocol:
        raise NotImplementedError

    @property
    def reload(self):
        raise NotImplementedError
class DataSourcePlayerStandingsClientProtocol:
    def retrieve_standings(self) -> list[PlayerStanding]:
        raise NotImplementedError

class DataSourcePlayerStandingsClientProviding:
    @property
    def data_source_player_standing_client(self) -> DataSourcePlayerStandingsClientProtocol:
        raise NotImplementedError