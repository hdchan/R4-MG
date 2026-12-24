from AppCore.Models import PlayerStanding


class DataSourcePlayerStandingsProtocol:

    @property
    def standings(self) -> list[PlayerStanding]:
        raise NotImplementedError


class DataSourcePlayerStandingsProviding:
    @property
    def data_source_player_standing(self) -> DataSourcePlayerStandingsProtocol:
        raise NotImplementedError


class DataSourcePlayerStandingsClientProtocol:
    def retrieve_standings(self, folder_dir_path: str | None) -> list[PlayerStanding]:
        return []
