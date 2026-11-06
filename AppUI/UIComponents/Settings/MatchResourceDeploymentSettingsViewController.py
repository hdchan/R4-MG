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
    RVerticallyExpandingSpacerWidget,
    VerticalBoxLayout
)

from .SettingsContainerChildProtocol import SettingsContainerChildProtocol
from AppUI.Models.MatchResourceDeploymentSettings import MatchResourceDeploymentSettings


class MatchResourceDeploymentSettingsViewController(SettingsContainerChildProtocol, FileSelectorSettingsViewControllerDelegate):
    def __init__(self, app_dependencies_provider: AppDependenciesInternalProviding):
        super().__init__()
        self._app_dependencies_provider = app_dependencies_provider
        self._mutable_configuration = app_dependencies_provider.app_ui_configuration_manager.mutable_configuration()
        self._match_resource_deployment_settings = self._mutable_configuration.match_resource_deployment_settings
        self._setup_view()

    def _setup_view(self):
        file_selector = FileSelectorSettingsViewController(
            self._app_dependencies_provider, MatchResourceDeploymentSettings.Keys.CSV_MAPPER_FILE_PATH, "CSV (*.csv)")
        file_selector.delegate = self

        VerticalBoxLayout([
            file_selector,

            HorizontalLabeledInputRow("CSV header key card name",
                                      LineEditText(text=self._match_resource_deployment_settings.csv_header_key_card_name, triggered_fn=self._match_resource_deployment_settings.set_csv_header_key_card_name)),

            HorizontalLabeledInputRow("CSV header key card subtitle",
                                      LineEditText(text=self._match_resource_deployment_settings.csv_header_key_card_subtitle, triggered_fn=self._match_resource_deployment_settings.set_csv_header_key_card_subtitle)),

            HorizontalLabeledInputRow("CSV header key custom asset file",
                                      LineEditText(text=self._match_resource_deployment_settings.csv_header_key_custom_asset_file_name, triggered_fn=self._match_resource_deployment_settings.set_csv_header_key_custom_asset_file_name)),

            RVerticallyExpandingSpacerWidget()
        ]).set_layout_to_widget(self)

    # MARK: - FileSelectorSettingsViewControllerDelegate
    def fs_file_name(self, config_key: str) -> str | None:
        return self._match_resource_deployment_settings.csv_mapper_file_path

    def fs_requested_to_remove_file(self, config_key: str):
        self._match_resource_deployment_settings.csv_mapper_file_path = None

    def fs_requested_to_set_file(self, config_key: str, file_path: str):
        self._match_resource_deployment_settings.csv_mapper_file_path = file_path

    def will_apply_settings(self, mutable_app_ui_configuration: MutableAppUIConfiguration) -> MutableAppUIConfiguration:
        mutable_app_ui_configuration.set_match_resource_deployment_settings(
            self._match_resource_deployment_settings)
        return mutable_app_ui_configuration
