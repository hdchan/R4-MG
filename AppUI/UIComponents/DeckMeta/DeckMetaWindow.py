from AppUI.AppDependenciesInternalProviding import AppDependenciesInternalProviding
from AppUI.UIComponents.Base import AppWindow
from .DeckMetaViewController import DeckMetaViewController


class DeckMetaWindow(AppWindow):
    def __init__(self,
                 app_dependencies_provider: AppDependenciesInternalProviding):
        super().__init__(app_dependencies_provider=app_dependencies_provider,
                         central_widget=DeckMetaViewController(
                             app_dependencies_provider),
                         window_config_identifier="player_standings",
                         default_width=400+900,
                         default_height=900)
        self.setWindowTitle("Deck Meta")
        
