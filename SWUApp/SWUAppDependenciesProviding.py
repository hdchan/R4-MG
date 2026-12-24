
from AppCore.DataSource.DataSourceCardSearch import (
    DataSourceCardSearch, DataSourceCardSearchDelegate)
from AppCore.DataSource.DraftList import DataSourceDraftListProviding
from AppCore.ImageResourceProcessor import ImageResourceProcessorProviding
from AppCore.Observation.ObservationTower import ObservationTower
from AppUI.Router.Router import Router

from .Assets import AssetProvider
from .Config.SWUAppConfiguration import SWUAppConfigurationManager


class SWUAppDependenciesProviding:
    @property
    def observation_tower(self) -> ObservationTower:
        raise NotImplementedError
    
    @property
    def router(self) -> Router:
        raise NotImplementedError

    @property
    def asset_provider(self) -> AssetProvider:
        raise NotImplementedError
    
    @property
    def configuration_manager(self) -> SWUAppConfigurationManager:
        raise NotImplementedError
    
    @property
    def image_resource_processor_provider(self) -> ImageResourceProcessorProviding:
        raise NotImplementedError

    @property
    def data_source_draft_list_provider(self) -> DataSourceDraftListProviding:
        raise NotImplementedError
    
    def new_data_source_card_search(self,
                                    delegate: DataSourceCardSearchDelegate) -> DataSourceCardSearch:
        raise NotImplementedError