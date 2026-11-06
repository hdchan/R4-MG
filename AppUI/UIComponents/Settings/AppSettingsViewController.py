

from AppUI.AppDependenciesInternalProviding import AppDependenciesInternalProviding
from AppUI.UIComponents.Settings.SettingsContainerChildProtocol import (
    SettingsContainerChildProtocol,
)
from R4UI import HorizontalBoxLayout, PushButton, RTabWidget, RWidget, VerticalBoxLayout

from .DraftListSettingsViewController import DraftListSettingsViewController
from .ImageDeploymentSettingsViewController import ImageDeploymentSettingsViewController
from .MatchResourceDeploymentSettingsViewController import (
    MatchResourceDeploymentSettingsViewController,
)
from .MeleeGGSettingsViewController import MeleeGGSettingsViewController
from .PlayerStandingsListSettingsViewController import (
    PlayerStandingsListSettingsViewController,
)
from .ToggleSettingsViewController import ToggleSettingsViewController


class AppSettingsViewController(RWidget):

    def __init__(self,
                 app_dependencies_provider: AppDependenciesInternalProviding):
        super().__init__()
        self._app_dependencies_provider = app_dependencies_provider
        self._app_ui_configuration_manager = app_dependencies_provider.app_ui_configuration_manager

        self._setup_view()

    def _setup_view(self):
        self.setWindowTitle("Settings")

        self._children: list[tuple[SettingsContainerChildProtocol, str]] = [
            (ImageDeploymentSettingsViewController(
                self._app_dependencies_provider), "Image Deployer"),
            (DraftListSettingsViewController(
                self._app_dependencies_provider), "Draft List"),
            (ToggleSettingsViewController(self._app_dependencies_provider), "Toggles"),
            (PlayerStandingsListSettingsViewController(
                self._app_dependencies_provider), "Player Standings List"),
            (MeleeGGSettingsViewController(
                self._app_dependencies_provider), "Melee.gg"),
            (MatchResourceDeploymentSettingsViewController(
                self._app_dependencies_provider), "Match Resource Deployment"),
        ]

        self._tab_widget = RTabWidget(self._children)

        VerticalBoxLayout([
            self._tab_widget,
            HorizontalBoxLayout([
                PushButton("Apply", self._apply),
                PushButton("Save && Close", self._save_and_close)
            ])
        ]).set_layout_to_widget(self)

    def set_current_tab(self, index: int):
        self._tab_widget.set_current_index(index)

    def _apply(self):
        current_mutable_configuration_instance = self._app_ui_configuration_manager.mutable_configuration()
        for c in self._children:
            current_mutable_configuration_instance = c[0].will_apply_settings(
                current_mutable_configuration_instance)
        self._app_ui_configuration_manager.save_configuration(
            current_mutable_configuration_instance)

    def _save_and_close(self):
        self._apply()
        self.close()
