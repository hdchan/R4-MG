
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
from AppCore.DataSource.DraftList import DataSourceDraftListProviding
from AppCore.DataSource.DraftListWindowResource import (
    DataSourceDraftListWindowResourceDeployerProtocol,
)
from AppCore.DataSource.ImageResourceDeployer import (
    DataSourceImageResourceDeployerProtocol,
)
from AppCore.DataSource.PlayerStandings import DataSourcePlayerStandingsProviding
from AppCore.ImageResourceProcessor import ImageResourceProcessorProviding
from AppCore.Observation.ObservationTower import ObservationTower
from AppCore.Service import DataSerializer, PlatformServiceProvider
from AppCore.Service.WebSocket import WebSocketServiceProtocol
from Libraries.Utilities.StringFormatter import StringFormatter
from AppCore.DataSource.DeckMeta.DataSourceDeckMetaProtocol import DataSourceDeckMetaProviding
from AppCore.DataSource.MatchesResourceDeployment.DataSourceMatchesResourceDeploymentProtocol import DataSourceMatchesResourceDeploymentProviding

class CoreDependenciesProviding:
    @property
    def data_source_image_resource_deployer(self) -> DataSourceImageResourceDeployerProtocol:
        raise Exception

    @property
    def observation_tower(self) -> ObservationTower:
        raise Exception

    @property
    def configuration_manager(self) -> ConfigurationManager:
        raise Exception

    @property
    def image_resource_processor_provider(self) -> ImageResourceProcessorProviding:
        raise Exception

    @property
    def platform_service_provider(self) -> PlatformServiceProvider:
        raise Exception

    @property
    def string_formatter(self) -> StringFormatter:
        raise Exception

    @property
    def data_serializer(self) -> DataSerializer:
        raise Exception

    def new_instance_card_search_data_source(self,
                                             delegate: DataSourceCardSearchDelegate,
                                             search_client_provider: DataSourceCardSearchClientProviding,
                                             ds_configuration: DataSourceCardSearch.DataSourceCardSearchConfiguration | None = None) -> DataSourceCardSearch:
        raise Exception

    def new_instance_custom_directory_search_data_source(self,
                                                         delegate: CustomDirectorySearchDataSourceDelegate) -> CustomDirectorySearchDataSource:
        raise Exception

    @property
    def data_source_draft_list_provider(self) -> DataSourceDraftListProviding:
        raise Exception

    @property
    def data_source_recent_published(self) -> DataSourceCachedHistory:
        raise Exception

    @property
    def data_source_draft_list_window_resource_deployer(self) -> DataSourceDraftListWindowResourceDeployerProtocol:
        raise Exception

    @property
    def data_source_player_standings_provider(self) -> DataSourcePlayerStandingsProviding:
        raise Exception

    @property
    def data_source_deck_meta_provider(self) -> DataSourceDeckMetaProviding:
        raise Exception

    @property
    def data_source_matches_provider(self) -> DataSourceMatchesResourceDeploymentProviding:
        raise Exception

    @property
    def websocket_service(self) -> WebSocketServiceProtocol:
        raise Exception

    @property
    def local_managed_sets_data_source(self) -> DataSourceLocallyManagedSets:
        raise Exception
