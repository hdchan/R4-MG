from AppCore.CoreDependenciesProviding import CoreDependenciesProviding
from AppCore.CoreDependenciesInternalProviding import CoreDependenciesInternalProviding
from AppCore.DataSource import (DataSourceCardSearchClientProviding,
                                DataSourceLocallyManagedSets)

from .Assets import AssetProvider
from .Configuration.AppUIConfiguration import AppUIConfigurationManager
from .Coordinators import ShortcutActionCoordinator
from .ExternalAppDependenciesProviding import ExternalAppDependenciesProviding
from .Router.Router import Router


class AppDependenciesInternalProviding(CoreDependenciesProviding):

    @property
    def router(self) -> Router:
        raise NotImplementedError

    @property
    def asset_provider(self) -> AssetProvider:
        raise NotImplementedError

    @property
    def shortcut_action_coordinator(self) -> ShortcutActionCoordinator:
        raise NotImplementedError

    @property
    def search_client_provider(self) -> DataSourceCardSearchClientProviding:
        raise NotImplementedError

    # @property
    # def local_managed_sets_data_source(self) -> DataSourceLocallyManagedSets:
    #     raise NotImplementedError

    @property
    def app_ui_configuration_manager(self) -> AppUIConfigurationManager:
        raise NotImplementedError

    @property
    def external_app_dependencies_provider(self) -> ExternalAppDependenciesProviding:
        raise NotImplementedError
