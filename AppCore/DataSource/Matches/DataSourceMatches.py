

from Libraries.Utilities.GeneralWorker import AsyncWorker

from .DataSourceMatchesClientProtocol import DataSourceMatchesClientProtocol
from .DataSourceMatchesProtocol import DataSourceMatchesProtocol


class DataSourceMatchesDelegate:
    def dsm_did_retrieve_matches_list_current(self, ds: 'DataSourceMatches', matches: list[str]):
        pass

class DataSourceMatches(DataSourceMatchesProtocol):
    def __init__(self, matches_client: DataSourceMatchesClientProtocol):
        self._matches_client = matches_client
        self._async_worker = AsyncWorker()
        self.delegate: DataSourceMatchesDelegate | None = None

    def retrieve_matches_list(self):
        def completed_with_result(result: list[str]):
            if self.delegate is not None:
                self.delegate.dsm_did_retrieve_matches_list_current(
                    self, result)

        def _runnable_fn():
            return self._matches_client.matches_list_current('498211')

        self._async_worker.run(_runnable_fn, completed_with_result)
