
from PySide6.QtCore import QTimer

from AppCore.Config import ConfigurationManager
from AppCore.Models import PlayerStanding
from AppCore.Observation import ObservationTower
from Libraries.Utilities.GeneralWorker import AsyncWorker

from .DataSourcePlayerStandingsProtocol import (
    DataSourcePlayerStandingsClientProtocol,
    DataSourcePlayerStandingsClientProviding,
    DataSourcePlayerStandingsProtocol,
)
from .Events import PlayerStandingsDidUpdate


class DataSourcePlayerStandings(DataSourcePlayerStandingsProtocol):

    def __init__(self,
                 configuration_manager: ConfigurationManager,
                 observation_tower: ObservationTower,
                 data_source_client_provider: DataSourcePlayerStandingsClientProviding):
        self._configuration_manager = configuration_manager
        self._observation_tower = observation_tower
        self._data_source_client_provider = data_source_client_provider
        self._async_worker = AsyncWorker()

        self._standings: list[PlayerStanding] = []

        self._retrieve_standings()

        self.timer = QTimer()
        self.timer.timeout.connect(self._retrieve_standings)
        
        duration = 1000 * 60 * 5
        assert(duration == 300_000)
        self.timer.start(duration) # 5 mins

    def reload(self):
        self.timer.start() # restart timer
        self._retrieve_standings()

    @property
    def _data_source_client(self) -> DataSourcePlayerStandingsClientProtocol:
        return self._data_source_client_provider.data_source_player_standing_client

    @property
    def standings(self) -> list[PlayerStanding]:
        return self._standings

    def _retrieve_standings(self):
        def completed_with_result(result: list[PlayerStanding]):
            self._match_list = result
            self._observation_tower.notify(PlayerStandingsDidUpdate())

        def _runnable_fn():
            self._standings = self._data_source_client.retrieve_standings()
        self._async_worker.run(_runnable_fn, completed_with_result)
