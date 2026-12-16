from typing import Any

from AppCore.DataSource.DeckMeta.DataSourceDeckMetaClientProtocol import (
    DataSourceDeckMetaClientProtocol,
)
from AppCore.DataSource.Matches.DataSourceMatchesClientProtocol import DataSourceMatchesClientProtocol
from Libraries.MeleeGGAPI.MeleeGGAPI import MeleeGGAPI
from SWUApp.SWUAppDependenciesProviding import SWUAppDependenciesProviding


class MeleeGGClient(DataSourceDeckMetaClientProtocol, DataSourceMatchesClientProtocol):
    def __init__(self, swu_app_dependencies_provider: SWUAppDependenciesProviding):
        self._swu_app_dependencies_provider = swu_app_dependencies_provider
        self._api = MeleeGGAPI()

    @property
    def _configuration_manager(self):
        return self._swu_app_dependencies_provider.configuration_manager

    @property
    def _credentialed_api(self) -> MeleeGGAPI:
        # self._configuration_manager.configuration.
        return self._api

    def deck_list_identifiers_ranked(self) -> list[str]:
        result = self._credentialed_api.get_decklist_list(1)
        return ['hi']

    def deck_details(self, identifier: str) -> dict[str, Any]:
        return {}

    def matches_list_current(self, tournament_id: str) -> list[Any]:
        result = self._credentialed_api.get_match_list_current(tournament_id)
        content = result['Content']
        return ['hi']
