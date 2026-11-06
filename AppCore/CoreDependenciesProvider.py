import atexit

from AppCore.Config import ConfigurationManager
from AppCore.DataSource import (
    CustomDirectorySearchDataSource,
    CustomDirectorySearchDataSourceDelegate,
    DataSourceCachedHistory,
    DataSourceLocallyManagedSets,
)
from AppCore.DataSource.DataSourceCardSearch import (
    DataSourceCardSearch,
    DataSourceCardSearchClientProviding,
    DataSourceCardSearchDelegate,
)
from AppCore.DataSource.DeckMeta import (
    DataSourceDeckMetaProvider,
    DataSourceDeckMetaProviding,
)
from AppCore.DataSource.DraftList import (
    DataSourceDraftListProvider,
    DataSourceDraftListProviding,
)
from AppCore.DataSource.DraftListWindowResource import (
    DataSourceDraftListWindowResourceDeployerProtocol,
    DataSourceDraftListWindowResourceDeployerProvider,
)
from AppCore.DataSource.ImageResourceDeployer import (
    DataSourceImageResourceDeployerProtocol,
    DataSourceImageResourceDeployerProvider,
    DataSourceRecentPublished,
)
from AppCore.DataSource.MatchesResourceDeployment import (
    DataSourceMatchesResourceDeploymentProvider,
    DataSourceMatchesResourceDeploymentProviding,
)
from AppCore.DataSource.PlayerStandings import (
    DataSourcePlayerStandingsProvider,
    DataSourcePlayerStandingsProviding,
)
from AppCore.ImageFetcher import ImageFetcherProvider
from AppCore.ImageResourceProcessor import (
    ImageResourceProcessor,
    ImageResourceProcessorProviding,
)
from AppCore.Models import ModelTransformer
from AppCore.Observation.Events import ApplicationEvent
from AppCore.Observation.ObservationTower import ObservationTower
from AppCore.Service import DataSerializer, PlatformServiceProvider
from AppCore.Service.WebSocket import (
    WebSocketModelLocalizer,
    WebSocketService,
    WebSocketServiceProtocol,
)
from Libraries.Utilities.StringFormatter import StringFormatter

from .CoreDependenciesInternalProviding import CoreDependenciesInternalProviding
from .CoreDependenciesProviding import CoreDependenciesProviding
from .ExternalCoreDependenciesProviding import ExternalCoreDependenciesProviding
from AppCore.Utilities.Encryptor import Encryptor

class CoreDependenciesProvider(CoreDependenciesProviding, CoreDependenciesInternalProviding):
    def __init__(self,
                 observation_tower: ObservationTower,
                 configuration_manager: ConfigurationManager,
                 model_transformer: ModelTransformer,
                 external_core_dependencies_provider: ExternalCoreDependenciesProviding):
        self._observation_tower = observation_tower
        self._model_transformer = model_transformer
        self._external_core_dependencies_provider = external_core_dependencies_provider
        self._string_formatter = StringFormatter()
        self._data_serializer = DataSerializer()

        self._configuration_manager = configuration_manager

        self._websocket_service = WebSocketService(self._observation_tower)
        self._websocket_model_localizer = WebSocketModelLocalizer(
            self._configuration_manager)

        self._encryptor = Encryptor(self._configuration_manager)

        self._platform_service_provider = PlatformServiceProvider(self._configuration_manager,
                                                                  self._observation_tower)

        self._image_resource_processor_provider = ImageResourceProcessor(ImageFetcherProvider(self._configuration_manager),
                                                                         self.observation_tower)

        self._data_source_recent_published = DataSourceRecentPublished(self._observation_tower,
                                                                       self._image_resource_processor_provider,
                                                                       self._configuration_manager,
                                                                       self._data_serializer)

        self._data_source_image_resource_deployer_provider = DataSourceImageResourceDeployerProvider(self._configuration_manager,
                                                                                                     self._observation_tower,
                                                                                                     self._image_resource_processor_provider,
                                                                                                     self._websocket_service,
                                                                                                     self._websocket_model_localizer,
                                                                                                     self._data_source_recent_published)

        self._data_source_draft_list_provider = DataSourceDraftListProvider(self._configuration_manager,
                                                                            self._observation_tower,
                                                                            self._data_serializer,
                                                                            self._websocket_service,
                                                                            self._websocket_model_localizer,
                                                                            self._data_source_image_resource_deployer_provider)

        self._data_source_draft_list_window_resource_deployer_provider = DataSourceDraftListWindowResourceDeployerProvider(self._configuration_manager,
                                                                                                                           self._observation_tower,
                                                                                                                           self._data_source_draft_list_provider,
                                                                                                                           self._data_serializer,
                                                                                                                           self._websocket_service)

        self._local_managed_sets_data_source = DataSourceLocallyManagedSets(self._configuration_manager,
                                                                            self._observation_tower,
                                                                            self._data_serializer,
                                                                            client=self._external_core_dependencies_provider.locally_managed_sets_client,
                                                                            model_transformer=model_transformer)

        self._data_source_player_standings_provider = DataSourcePlayerStandingsProvider(self._configuration_manager,
                                                                                        self._observation_tower,
                                                                                        self._external_core_dependencies_provider.player_standings_data_source_client_provider)

        self._data_source_deck_meta_provider = DataSourceDeckMetaProvider(self._configuration_manager,
                                                                          self._observation_tower,
                                                                          self._external_core_dependencies_provider.data_source_deck_meta_client)

        self._data_source_matches_provider = DataSourceMatchesResourceDeploymentProvider(self,
                                                                                         self._external_core_dependencies_provider.data_source_matches_client)

        atexit.register(self._cleanup)

    @property
    def model_transformer(self) -> ModelTransformer:
        return self._model_transformer

    @property
    def image_resource_processor_provider(self) -> ImageResourceProcessorProviding:
        return self._image_resource_processor_provider

    @property
    def data_source_image_resource_deployer(self) -> DataSourceImageResourceDeployerProtocol:
        return self._data_source_image_resource_deployer_provider.data_source_image_resource_deployer

    @property
    def observation_tower(self) -> ObservationTower:
        return self._observation_tower

    @property
    def configuration_manager(self) -> ConfigurationManager:
        return self._configuration_manager

    @property
    def platform_service_provider(self) -> PlatformServiceProvider:
        return self._platform_service_provider

    @property
    def data_serializer(self) -> DataSerializer:
        return self._data_serializer

    @property
    def string_formatter(self) -> StringFormatter:
        return self._string_formatter

    def new_instance_card_search_data_source(self,
                                             delegate: DataSourceCardSearchDelegate,
                                             search_client_provider: DataSourceCardSearchClientProviding,
                                             ds_configuration: DataSourceCardSearch.DataSourceCardSearchConfiguration | None = None) -> DataSourceCardSearch:
        ds = DataSourceCardSearch(self,
                                  search_client_provider,
                                  ds_configuration)
        ds.delegate = delegate
        return ds

    def new_instance_custom_directory_search_data_source(self,
                                                         delegate: CustomDirectorySearchDataSourceDelegate) -> CustomDirectorySearchDataSource:
        ds = CustomDirectorySearchDataSource(self)
        ds.delegate = delegate
        return ds

    @property
    def data_source_draft_list_provider(self) -> DataSourceDraftListProviding:
        return self._data_source_draft_list_provider

    @property
    def data_source_recent_published(self) -> DataSourceCachedHistory:
        return self._data_source_recent_published

    @property
    def data_source_draft_list_window_resource_deployer(self) -> DataSourceDraftListWindowResourceDeployerProtocol:
        return self._data_source_draft_list_window_resource_deployer_provider.draft_list_window_resource_data_source

    @property
    def local_managed_sets_data_source(self) -> DataSourceLocallyManagedSets:
        return self._local_managed_sets_data_source

    @property
    def data_source_player_standings_provider(self) -> DataSourcePlayerStandingsProviding:
        return self._data_source_player_standings_provider

    @property
    def data_source_deck_meta_provider(self) -> DataSourceDeckMetaProviding:
        return self._data_source_deck_meta_provider

    @property
    def data_source_matches_provider(self) -> DataSourceMatchesResourceDeploymentProviding:
        return self._data_source_matches_provider

    @property
    def search_client_provider(self) -> DataSourceCardSearchClientProviding:
        return self._external_core_dependencies_provider.data_source_card_search_client_provider(self._local_managed_sets_data_source)

    @property
    def websocket_service(self) -> WebSocketServiceProtocol:
        return self._websocket_service

    @property
    def encryptor(self) -> Encryptor:
        return self._encryptor

    def _cleanup(self):
        print("Performing cleanup before exit...")
        self._observation_tower.notify(ApplicationEvent(
            ApplicationEvent.EventType.APP_WILL_TERMINATE))
