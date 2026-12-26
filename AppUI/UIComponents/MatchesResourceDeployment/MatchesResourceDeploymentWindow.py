from AppUI.AppDependenciesInternalProviding import AppDependenciesInternalProviding
from AppUI.UIComponents.Base import AppWindow
from AppUI.UIComponents.Menu.AppMenuBarBuilder import AppMenuBarBuilder

from .MatchesResourceDeploymentViewController import (
    MatchesResourceDeploymentViewController,
)


class MatchesResourceDeploymentWindow(AppWindow):
    def __init__(self,
                 app_dependencies_provider: AppDependenciesInternalProviding):
        super().__init__(app_dependencies_provider=app_dependencies_provider,
                         central_widget=MatchesResourceDeploymentViewController(
                             app_dependencies_provider),
                         window_config_identifier="matches_resource_deployment",
                         default_width=300,
                         default_height=600)
        self.configuration_manager = app_dependencies_provider.configuration_manager
        self.asset_provider = app_dependencies_provider.asset_provider
        self._observation_tower = app_dependencies_provider.observation_tower
        self._router = app_dependencies_provider.router
        self._menu_bar_builder = AppMenuBarBuilder(app_dependencies_provider)
        self.setWindowTitle("Matches Resource Deployment")
        
        self._menu_bar_builder.build_match_resource_deployment_menu_bar(self)