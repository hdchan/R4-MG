from PySide6.QtWidgets import QFileDialog

from AppCore.Observation.Events import ConfigurationUpdatedEvent
from AppCore.Observation.ObservationTower import (
    TransmissionProtocol,
    TransmissionReceiverProtocol,
)
from AppUI.AppDependenciesInternalProviding import AppDependenciesInternalProviding
from R4UI import Label, PushButton, RWidget, VerticalBoxLayout, HorizontalBoxLayout


class FileSelectorSettingsViewController(RWidget, TransmissionReceiverProtocol):
    def __init__(self, app_dependencies_provider: AppDependenciesInternalProviding, file_configuration_key: str, file_format: str):
        super().__init__()
        self._app_dependencies_provider = app_dependencies_provider
        self._configuration_manager = app_dependencies_provider.configuration_manager
        self._file_configuration_key = file_configuration_key
        self._router = app_dependencies_provider.router
        self._file_format = file_format

        self._app_dependencies_provider.observation_tower.subscribe_multi(
            self, [ConfigurationUpdatedEvent])

        self._setup_view()

    def _setup_view(self):
        self._file_label = Label()
        self._remove_file_button = PushButton("Remove file", self._remove_file)
        VerticalBoxLayout([
            self._file_label,
            HorizontalBoxLayout([
                PushButton("Set file", self._select_file),
                self._remove_file_button
            ])
            
        ]).set_layout_to_widget(self)

        self._sync_ui()

    def _sync_ui(self):
        file_name = self._configuration_manager.configuration.configuration_for_key(
            self._file_configuration_key)
        if file_name is None:
            self._file_label.set_text("no file selected")
            self._remove_file_button.setEnabled(False)
        elif type(file_name) is str:
            self._file_label.set_text(file_name)
            self._remove_file_button.setEnabled(True)
        else:
            self._file_label.set_text("Error: incompatible file name")
            self._remove_file_button.setEnabled(False)

    def _select_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self,
                                                   "Select file",
                                                   None,
                                                   f"{self._file_format};;All Files (*)")
        if file_path:
            mutable_configuration = self._configuration_manager.mutable_configuration()
            mutable_configuration.set_configuration_for_key(
                self._file_configuration_key, file_path)
            self._configuration_manager.save_configuration(
                mutable_configuration)

    def _remove_file(self):
        file_name = self._configuration_manager.configuration.configuration_for_key(
            self._file_configuration_key)
        if self._router.prompt_accept("Remove file?", f"Are you sure you want to remove {file_name}?"):
            mutable_configuration = self._configuration_manager.mutable_configuration()
            mutable_configuration.set_configuration_for_key(
                self._file_configuration_key, None)
            self._configuration_manager.save_configuration(mutable_configuration)

    def handle_observation_tower_event(self, event: TransmissionProtocol) -> None:
        if type(event) is ConfigurationUpdatedEvent:
            self._sync_ui()
