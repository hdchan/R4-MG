# Refactor to another location

from AppCore.Utilities.Encryptor import Encryptor
from AppUI.AppDependenciesInternalProviding import AppDependenciesInternalProviding
from AppUI.Configuration import MutableAppUIConfiguration
from R4UI import (
    HorizontalLabeledInputRow,
    LineEditText,
    RVerticallyExpandingSpacer,
    VerticalBoxLayout,
    VerticalGroupBox,
)

from .SettingsContainerChildProtocol import SettingsContainerChildProtocol


class MeleeGGSettingsViewController(SettingsContainerChildProtocol):
    def __init__(self, app_dependencies_provider: AppDependenciesInternalProviding):
        super().__init__()
        self._app_dependencies_provider = app_dependencies_provider
        self._mutable_configuration = app_dependencies_provider.app_ui_configuration_manager.mutable_configuration()
        self._setup_view()

    @property
    def _encryptor(self) -> Encryptor:
        return self._app_dependencies_provider.encryptor

    def _setup_view(self):
        decrypted_client_id = self._encryptor.decrypt(
            self._mutable_configuration.melee_gg_client_id)
        decrypted_client_secret = self._encryptor.decrypt(
            self._mutable_configuration.melee_gg_client_secret)
        VerticalBoxLayout([
            VerticalGroupBox([
                HorizontalLabeledInputRow("Client Id",
                                          LineEditText(text=decrypted_client_id, triggered_fn=lambda x: self._mutable_configuration.set_melee_gg_client_id(self._encryptor.encrypt(x)), placeholder_text="Client Id").configure_as_password()),

                HorizontalLabeledInputRow("Client Secret",
                                          LineEditText(text=decrypted_client_secret, triggered_fn=lambda x: self._mutable_configuration.set_melee_gg_client_secret(self._encryptor.encrypt(x)), placeholder_text="Client Secret").configure_as_password()),
            ])
        ]).set_layout_to_widget(self).add_spacer(RVerticallyExpandingSpacer())

    def will_apply_settings(self, mutable_app_ui_configuration: MutableAppUIConfiguration) -> MutableAppUIConfiguration:
        mutable_app_ui_configuration.set_melee_gg_client_id(
            self._mutable_configuration.melee_gg_client_id)
        mutable_app_ui_configuration.set_melee_gg_client_secret(
            self._mutable_configuration.melee_gg_client_secret)

        return mutable_app_ui_configuration
