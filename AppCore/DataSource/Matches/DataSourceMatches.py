

from AppCore.Config import ConfigurationManager
from AppCore.CoreDependenciesInternalProviding import CoreDependenciesInternalProviding
from AppCore.Observation.ObservationTower import ObservationTower
from Libraries.Utilities.GeneralWorker import AsyncWorker

from .DataSourceMatchesClientProtocol import DataSourceMatchesClientProtocol
from .DataSourceMatchesProtocol import DataSourceMatchesProtocol, Match
from .Events.MatchListUpdatedEvent import MatchListUpdatedEvent


class DataSourceMatches(DataSourceMatchesProtocol):
    def __init__(self,
                 core_dependencies_internal_provider: CoreDependenciesInternalProviding,
                 matches_client: DataSourceMatchesClientProtocol):
        self._core_dependencies_internal_provider = core_dependencies_internal_provider
        self._observation_tower = self._core_dependencies_internal_provider.observation_tower
        
        self._matches_client = matches_client
        self._async_worker = AsyncWorker()
        self._match_list: list[Match] = []

    @property
    def match_list(self) -> list[Match]:
        return self._match_list

    def retrieve_matches_list(self, tournament_id: str):
        def completed_with_result(result: list[Match]):
            self._match_list = result
            self._observation_tower.notify(MatchListUpdatedEvent())

        def _runnable_fn():
            return self._matches_client.matches_list_current(tournament_id)

        self._async_worker.run(_runnable_fn, completed_with_result)
