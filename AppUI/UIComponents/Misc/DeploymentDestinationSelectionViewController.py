from AppCore.Config import Configuration
from AppCore.DataSource.ImageResourceDeployer.DataSourceImageResourceDeployerProtocol import (
    DataSourceImageResourceDeployerProtocol,
)
from AppCore.Models import DeploymentCardResource
from AppUI.AppDependenciesInternalProviding import AppDependenciesInternalProviding
from R4UI import RComboBox


class DeploymentDestinationSelectionViewControllerDelegate:
    def dds_deployment_destination_selection_changed(self, deployment_card_resource: DeploymentCardResource | None):
        raise Exception

class DeploymentDestinationSelectionViewController(RComboBox):
    def __init__(self, app_dependencies_provider: AppDependenciesInternalProviding):
        super().__init__()
        self._app_dependencies_provider = app_dependencies_provider
        self._configuration_manager = app_dependencies_provider.configuration_manager
        self._selected_destination: DeploymentCardResource | None = None
        self.delegate: DeploymentDestinationSelectionViewControllerDelegate | None = None
        # self._setup_view()

    @property
    def _data_source_image_resource_deployer(self) -> DataSourceImageResourceDeployerProtocol:
        return self._app_dependencies_provider.data_source_image_resource_deployer

    @property
    def _configuration(self) -> Configuration:
        return self._configuration_manager.configuration

    @property
    def _deployment_resources(self) -> list[DeploymentCardResource]:
        return self._data_source_image_resource_deployer.deployment_resources

    def set_selected_destination_from_string(self, destination_file_name_with_ext: str | None):
        self._selected_destination = None
        for d in self._deployment_resources:
            if d.production_resource.file_name_with_ext == destination_file_name_with_ext:
                self._selected_destination = d
                break

        self.reset_deployment_destination_selection()

    def reset_deployment_destination_selection(self):
        try:
            # we need to specify what we want to disconnect, otherwise it won't disconnect
            self.currentIndexChanged.disconnect(
                self._deployment_destination_selection_changed)
        except Exception:
            pass

        self.clear()
        self.addItem("None")

        for d in self._deployment_resources:
            self.addItem(d.production_resource.file_name_with_ext, d)

        if self._selected_destination:
            index = self.findData(self._selected_destination)
            if index >= 0:
                self.setCurrentIndex(index)
        else:
            # self.setCurrentText("")
            self.setCurrentIndex(-1)
        self.currentIndexChanged.connect(
            self._deployment_destination_selection_changed)

    def _deployment_destination_selection_changed(self, val: int):
        self._selected_destination = None
        if val > 0:
            data = self.itemData(val)
            self._selected_destination = data
        if self.delegate is not None:
            self.delegate.dds_deployment_destination_selection_changed(self._selected_destination)
