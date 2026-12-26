# Refactor to another location

from AppUI.AppDependenciesInternalProviding import AppDependenciesInternalProviding
from AppUI.Configuration import MutableAppUIConfiguration
from AppUI.UIComponents.Misc.FileSelectorSettingsViewController import (
    FileSelectorSettingsViewController,
    FileSelectorSettingsViewControllerDelegate,
)
from R4UI import (
    HorizontalLabeledInputRow,
    LineEditText,
    RCheckBox,
    RVerticallyExpandingSpacerWidget,
    VerticalBoxLayout,
    VerticalGroupBox,
    VerticalLayoutWidget,
)

from .SettingsContainerChildProtocol import SettingsContainerChildProtocol


class MatchResourceDeploymentSettings(SettingsContainerChildProtocol, FileSelectorSettingsViewControllerDelegate):
    def __init__(self, app_dependencies_provider: AppDependenciesInternalProviding):
        super().__init__()

        self._mutable_configuration = app_dependencies_provider.app_ui_configuration_manager.mutable_configuration()
        

        file_selector = FileSelectorSettingsViewController(
                app_dependencies_provider, MutableAppUIConfiguration.Keys.MATCH_TO_CUSTOM_ASSET_MAP_FILE_KEY, "CSV (*.csv)")
        file_selector.delegate = self

        VerticalBoxLayout([
            file_selector,
            RVerticallyExpandingSpacerWidget()
        ]).set_layout_to_widget(self)

    # MARK: - FileSelectorSettingsViewControllerDelegate
    def fs_file_name(self, config_key: str) -> str | None:
        return self._mutable_configuration.match_to_custom_asset_map_file

    def fs_requested_to_remove_file(self, config_key: str):
        self._mutable_configuration.set_match_to_custom_asset_map_file(None)

    def fs_requested_to_set_file(self, config_key: str, file_path: str):
        self._mutable_configuration.set_match_to_custom_asset_map_file(file_path)

    def will_apply_settings(self, mutable_app_ui_configuration: MutableAppUIConfiguration) -> MutableAppUIConfiguration:
        mutable_app_ui_configuration.set_match_to_custom_asset_map_file(self._mutable_configuration.match_to_custom_asset_map_file)
        return mutable_app_ui_configuration
