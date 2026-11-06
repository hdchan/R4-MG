

from AppCore.Utilities.Encryptor import Encryptor
from AppUI.Configuration.AppUIConfiguration import AppUIConfiguration
from Libraries.MeleeGGAPI.MeleeGGAPI import MeleeGGAPI
from SWUApp.Config.SWUAppConfiguration import SWUAppConfigurationManager
from SWUApp.SWUAppDependenciesProviding import SWUAppDependenciesProviding
from .MeleeConfigState import MeleeConfigState

class MeleeGGCredentialedClientProvider:
    def __init__(self, swu_app_dependencies_provider: SWUAppDependenciesProviding):
        self._swu_app_dependencies_provider = swu_app_dependencies_provider
        self._api = MeleeGGAPI()
        self._state = MeleeConfigState()

    @property
    def _configuration_manager(self) -> SWUAppConfigurationManager:
        return self._swu_app_dependencies_provider.configuration_manager

    @property
    def _encryptor(self) -> Encryptor:
        return self._swu_app_dependencies_provider.encryptor

    @property
    def credentialed_api(self) -> MeleeGGAPI:
        # TODO: refactor so keys are static variables that can be referenced
        encrypted_client_id = self._configuration_manager.configuration.core_configuration.configuration_for_key(
            AppUIConfiguration.Keys.MELEE_GG_CLIENT_ID)
        encrypted_client_secret = self._configuration_manager.configuration.core_configuration.configuration_for_key(
            AppUIConfiguration.Keys.MELEE_GG_CLIENT_SECRET)
        client_id = self._encryptor.decrypt(encrypted_client_id)
        client_secret = self._encryptor.decrypt(encrypted_client_secret)
        self._api.set_credentials(
            client_id=client_id, client_secret=client_secret)
        return self._api

    @property
    def state_config(self) -> MeleeConfigState:
        return self._state