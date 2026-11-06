
from typing import Any

from AppCore.DataSource.DeckMeta.DataSourceDeckMetaClientProtocol import (
    DataSourceDeckMetaClientProtocol,
)
from Libraries.MeleeGGAPI.MeleeGGAPI import MeleeGGAPI
from SWUApp.Config.SWUAppConfiguration import SWUAppConfigurationManager
from SWUApp.SWUAppDependenciesProviding import SWUAppDependenciesProviding


class DeckMetaClientProvider(DataSourceDeckMetaClientProtocol):
    def __init__(self, swu_app_dependencies_provider: SWUAppDependenciesProviding):
        self._swu_app_dependencies_provider = swu_app_dependencies_provider

    @property
    def _configuration_manager(self) -> SWUAppConfigurationManager:
        return self._swu_app_dependencies_provider.configuration_manager

    @property
    def _credentialed_api(self) -> MeleeGGAPI:
        return self._swu_app_dependencies_provider.credentialed_melee_gg_client_provider.credentialed_api

    def deck_list_identifiers_ranked(self) -> list[str]:
        result = self._credentialed_api.get_decklist_list(1)
        return ['hi']

    def deck_details(self, identifier: str) -> dict[str, Any]:
        return {}
