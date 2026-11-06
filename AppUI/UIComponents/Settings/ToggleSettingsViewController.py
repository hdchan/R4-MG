from AppUI.AppDependenciesInternalProviding import AppDependenciesInternalProviding
from AppUI.Configuration import MutableAppUIConfiguration
from R4UI import (
    HorizontalLabeledInputRow,
    RCheckBox,
    RVerticallyExpandingSpacer,
    VerticalBoxLayout,
    VerticalGroupBox,
)

from .SettingsContainerChildProtocol import SettingsContainerChildProtocol


class ToggleSettingsViewController(SettingsContainerChildProtocol):
    def __init__(self, app_dependencies_provider: AppDependenciesInternalProviding):
        super().__init__()

        self._mutable_configuration = app_dependencies_provider.app_ui_configuration_manager.mutable_configuration()
        
        VerticalBoxLayout([
            VerticalGroupBox([
                HorizontalLabeledInputRow("Launch draft list image preview on startup", 
                                          RCheckBox(lambda x: self._mutable_configuration.core_mutable_configuration.set_is_draft_list_image_preview_enabled(x), self._mutable_configuration.core_configuration.is_draft_list_image_preview_enabled)),
                                          
            ])
        ]).set_layout_to_widget(self).add_spacer(RVerticallyExpandingSpacer())

    def will_apply_settings(self, mutable_app_ui_configuration: MutableAppUIConfiguration) -> MutableAppUIConfiguration:
        mutable_app_ui_configuration.core_mutable_configuration.set_is_draft_list_image_preview_enabled(self._mutable_configuration.core_configuration.is_draft_list_image_preview_enabled)

        return mutable_app_ui_configuration