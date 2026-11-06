
from AppCore.Models.LocalCardResource import LocalCardResource


class DataSourceSelectedLocalCardResourceProtocol:
    @property
    def selected_local_resource(self) -> LocalCardResource | None:
        return None

class LocalResourceDataSourceProviding:
    @property
    def data_source(self) -> DataSourceSelectedLocalCardResourceProtocol:
        raise NotImplementedError