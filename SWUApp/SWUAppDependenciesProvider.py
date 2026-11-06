
from collections.abc import Callable

from AppCore.DataSource.DataSourceCardSearch import (
    DataSourceCardSearch,
    DataSourceCardSearchDelegate,
)
from AppCore.DataSource.DraftList import DataSourceDraftListProviding
from AppCore.DataSource.MatchesResourceDeployment.DataSourceMatchesResourceDeploymentProtocol import (
    DataSourceMatchesResourceDeploymentProviding,
)
from AppCore.DataSource.PlayerStandings.DataSourcePlayerStandingsProtocol import (
    DataSourcePlayerStandingsProviding,
)
from AppCore.ImageResourceProcessor import ImageResourceProcessorProviding
from AppCore.Observation.ObservationTower import ObservationTower
from AppCore.Utilities.Encryptor import Encryptor
from AppUI.AppDependenciesInternalProviding import AppDependenciesInternalProviding
from AppUI.Router.Router import Router
from SWUApp.MeleeGG.MeleeGGCredentialedClientProvider import (
    MeleeGGCredentialedClientProvider,
)
from SWUApp.MeleeGG.MeleeGGCredentialedClientProviding import (
    MeleeGGCredentialedClientProviding,
)

from .Assets import AssetProvider
from .Config.SWUAppConfiguration import SWUAppConfigurationManager
from .SWUAppDependenciesProviding import SWUAppDependenciesProviding


class SWUAppDependenciesProvider(SWUAppDependenciesProviding):

    def __init__(self,
                 lazy_app_ui_dependencies_provider: Callable[[], AppDependenciesInternalProviding]):
        self._lazy_app_ui_dependencies_provider = lazy_app_ui_dependencies_provider
        self._asset_provider = AssetProvider()
        self._configuration_manager: SWUAppConfigurationManager | None = None
        self._credentialed_melee_gg_client_provider: MeleeGGCredentialedClientProviding | None = None

    @property
    def _app_ui_dependencies_provider(self) -> AppDependenciesInternalProviding:
        return self._lazy_app_ui_dependencies_provider()

    @property
    def router(self) -> Router:
        return self._app_ui_dependencies_provider.router

    @property
    def observation_tower(self) -> ObservationTower:
        return self._app_ui_dependencies_provider.observation_tower

    @property
    def asset_provider(self) -> AssetProvider:
        return self._asset_provider

    @property
    def configuration_manager(self) -> SWUAppConfigurationManager:
        if self._configuration_manager is None:
            self._configuration_manager = SWUAppConfigurationManager(
                self._app_ui_dependencies_provider.configuration_manager)
        return self._configuration_manager

    @property
    def image_resource_processor_provider(self) -> ImageResourceProcessorProviding:
        return self._app_ui_dependencies_provider.image_resource_processor_provider

    @property
    def data_source_draft_list_provider(self) -> DataSourceDraftListProviding:
        return self._app_ui_dependencies_provider.data_source_draft_list_provider

    @property
    def data_source_match_resource_deployment_provider(self) -> DataSourceMatchesResourceDeploymentProviding:
        return self._app_ui_dependencies_provider.data_source_matches_provider

    @property
    def data_source_player_standings_provider(self) -> DataSourcePlayerStandingsProviding:
        return self._app_ui_dependencies_provider.data_source_player_standings_provider

    def new_data_source_card_search(self,
                                    delegate: DataSourceCardSearchDelegate) -> DataSourceCardSearch:
        return self._app_ui_dependencies_provider.new_instance_card_search_data_source(delegate,
                                                                                       self._app_ui_dependencies_provider.search_client_provider)

    @property
    def encryptor(self) -> Encryptor:
        return self._app_ui_dependencies_provider.encryptor

    @property
    def credentialed_melee_gg_client_provider(self) -> MeleeGGCredentialedClientProviding:
        if self._credentialed_melee_gg_client_provider is None:
            self._credentialed_melee_gg_client_provider = MeleeGGCredentialedClientProvider(self)
        return self._credentialed_melee_gg_client_provider
