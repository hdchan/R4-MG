from PySide6.QtWidgets import QFileDialog

from AppCore.Observation.Events import ConfigurationUpdatedEvent
from AppCore.Observation.ObservationTower import (
    TransmissionProtocol,
    TransmissionReceiverProtocol,
)
from AppUI.AppDependenciesInternalProviding import AppDependenciesInternalProviding
from R4UI import HorizontalBoxLayout, Label, PushButton, RWidget, VerticalBoxLayout


class FileSelectorSettingsViewControllerDelegate:
    def fs_file_name(self, config_key: str) -> str | None:
        raise NotImplementedError

    def fs_requested_to_remove_file(self, config_key: str):
        raise NotImplementedError

    def fs_requested_to_set_file(self, config_key: str, file_path: str):
        raise NotImplementedError


class FileSelectorSettingsViewController(RWidget, TransmissionReceiverProtocol):
    def __init__(self,
                 app_dependencies_provider: AppDependenciesInternalProviding,
                 file_configuration_key: str,
                 file_format: str):
        super().__init__()
        self._app_dependencies_provider = app_dependencies_provider
        self._configuration_manager = app_dependencies_provider.configuration_manager
        self._file_configuration_key = file_configuration_key
        self._router = app_dependencies_provider.router
        self._file_format = file_format
        self._delegate: FileSelectorSettingsViewControllerDelegate | None = None

        self._setup_view()

    @property
    def delegate(self) -> FileSelectorSettingsViewControllerDelegate | None:
        return self._delegate

    @delegate.setter
    def delegate(self, value: FileSelectorSettingsViewControllerDelegate | None):
        self._delegate = value
        self._sync_ui()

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
        if self.delegate and self.delegate.fs_file_name:
            file_name = self.delegate.fs_file_name(self._file_configuration_key)
            if file_name:
                self._file_label.set_text(file_name)
                self._remove_file_button.setEnabled(True)
                return
        
        self._file_label.set_text("no file selected")
        self._remove_file_button.setEnabled(False)

    def _select_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self,
                                                   "Select file",
                                                   None,
                                                   f"{self._file_format};;All Files (*)")
        if file_path and self.delegate:
            self.delegate.fs_requested_to_set_file(self._file_configuration_key, file_path)
            self._sync_ui()

    def _remove_file(self):
        if self.delegate:
            file_name = self.delegate.fs_file_name(self._file_configuration_key)
            if file_name and self._router.prompt_accept("Remove file?", f"Are you sure you want to remove {file_name}?"):
                self.delegate.fs_requested_to_remove_file(self._file_configuration_key)
                self._sync_ui()