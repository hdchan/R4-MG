# Refactor to another location

from AppUI.AppDependenciesInternalProviding import AppDependenciesInternalProviding
from AppUI.Configuration import MutableAppUIConfiguration
from R4UI import (
    HorizontalLabeledInputRow,
    LineEditText,
    RCheckBox,
    RVerticallyExpandingSpacer,
    VerticalBoxLayout,
    VerticalGroupBox,
)

from .SettingsContainerChildProtocol import SettingsContainerChildProtocol


class MeleeGGSettingsViewController(SettingsContainerChildProtocol):
    def __init__(self, app_dependencies_provider: AppDependenciesInternalProviding):
        super().__init__()

        self._mutable_configuration = app_dependencies_provider.app_ui_configuration_manager.mutable_configuration()

        VerticalBoxLayout([
            VerticalGroupBox([
                HorizontalLabeledInputRow("Client Id",
                                          LineEditText(text=self._mutable_configuration.melee_gg_client_id, triggered_fn=lambda x: self._mutable_configuration.set_melee_gg_client_id(x), placeholder_text="Client Id")),

                HorizontalLabeledInputRow("Client Secret",
                                          LineEditText(text=self._mutable_configuration.melee_gg_client_secret, triggered_fn=lambda x: self._mutable_configuration.set_melee_gg_client_secret(x), placeholder_text="Client Secret")),
            ])
        ]).set_layout_to_widget(self).add_spacer(RVerticallyExpandingSpacer())

    def will_apply_settings(self, mutable_app_ui_configuration: MutableAppUIConfiguration) -> MutableAppUIConfiguration:
        mutable_app_ui_configuration.set_melee_gg_client_id(
            self._mutable_configuration.melee_gg_client_id)

        mutable_app_ui_configuration.set_melee_gg_client_secret(
            self._mutable_configuration.melee_gg_client_secret)

        return mutable_app_ui_configuration
