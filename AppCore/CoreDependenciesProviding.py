
from AppCore.Config import ConfigurationManager
from AppCore.DataSource import DataSourceLocallyManagedSets
from AppCore.DataSource.DataSourceCachedHistory import DataSourceCachedHistory
from AppCore.DataSource.DataSourceCardSearch import (
    DataSourceCardSearch,
    DataSourceCardSearchClientProviding,
    DataSourceCardSearchDelegate,
)
from AppCore.DataSource.DataSourceCustomDirectorySearch import (
    CustomDirectorySearchDataSource,
    CustomDirectorySearchDataSourceDelegate,
)
from AppCore.DataSource.DeckMeta.DataSourceDeckMetaProtocol import (
    DataSourceDeckMetaProviding,
)
from AppCore.DataSource.DraftList import DataSourceDraftListProviding
from AppCore.DataSource.DraftListWindowResource import (
    DataSourceDraftListWindowResourceDeployerProtocol,
)
from AppCore.DataSource.ImageResourceDeployer import (
    DataSourceImageResourceDeployerProtocol,
)
from AppCore.DataSource.MatchesResourceDeployment.DataSourceMatchesResourceDeploymentProtocol import (
    DataSourceMatchesResourceDeploymentProviding,
)
from AppCore.DataSource.PlayerStandings import DataSourcePlayerStandingsProviding
from AppCore.ImageResourceProcessor import ImageResourceProcessorProviding
from AppCore.Observation.ObservationTower import ObservationTower
from AppCore.Service import DataSerializer, PlatformServiceProvider
from AppCore.Service.WebSocket import WebSocketServiceProtocol
from Libraries.Utilities.StringFormatter import StringFormatter
from AppCore.Utilities.Encryptor import Encryptor

class CoreDependenciesProviding:
    @property
    def data_source_image_resource_deployer(self) -> DataSourceImageResourceDeployerProtocol:
        raise NotImplementedError

    @property
    def observation_tower(self) -> ObservationTower:
        raise NotImplementedError

    @property
    def configuration_manager(self) -> ConfigurationManager:
        raise NotImplementedError

    @property
    def image_resource_processor_provider(self) -> ImageResourceProcessorProviding:
        raise NotImplementedError

    @property
    def platform_service_provider(self) -> PlatformServiceProvider:
        raise NotImplementedError

    @property
    def string_formatter(self) -> StringFormatter:
        raise NotImplementedError

    @property
    def data_serializer(self) -> DataSerializer:
        raise NotImplementedError

    def new_instance_card_search_data_source(self,
                                             delegate: DataSourceCardSearchDelegate,
                                             search_client_provider: DataSourceCardSearchClientProviding,
                                             ds_configuration: DataSourceCardSearch.DataSourceCardSearchConfiguration | None = None) -> DataSourceCardSearch:
        raise NotImplementedError

    def new_instance_custom_directory_search_data_source(self,
                                                         delegate: CustomDirectorySearchDataSourceDelegate) -> CustomDirectorySearchDataSource:
        raise NotImplementedError

    @property
    def data_source_draft_list_provider(self) -> DataSourceDraftListProviding:
        raise NotImplementedError

    @property
    def data_source_recent_published(self) -> DataSourceCachedHistory:
        raise NotImplementedError

    @property
    def data_source_draft_list_window_resource_deployer(self) -> DataSourceDraftListWindowResourceDeployerProtocol:
        raise NotImplementedError

    @property
    def data_source_player_standings_provider(self) -> DataSourcePlayerStandingsProviding:
        raise NotImplementedError

    @property
    def data_source_deck_meta_provider(self) -> DataSourceDeckMetaProviding:
        raise NotImplementedError

    @property
    def data_source_matches_provider(self) -> DataSourceMatchesResourceDeploymentProviding:
        raise NotImplementedError

    @property
    def websocket_service(self) -> WebSocketServiceProtocol:
        raise NotImplementedError

    @property
    def local_managed_sets_data_source(self) -> DataSourceLocallyManagedSets:
        raise NotImplementedError

    @property
    def encryptor(self) -> Encryptor:
        raise NotImplementedError
