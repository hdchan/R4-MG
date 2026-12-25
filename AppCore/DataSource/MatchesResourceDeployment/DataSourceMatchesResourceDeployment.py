

import csv
from pathlib import Path

from AppCore.CoreDependenciesInternalProviding import CoreDependenciesInternalProviding
from AppCore.DataSource.DataSourceCustomDirectorySearch import (
    CustomDirectorySearchDataSource,
    CustomDirectorySearchDataSourceDelegate,
)
from AppCore.Models import (
    DeploymentCardResource,
    LocalCardResource,
    SearchConfiguration,
)
from Libraries.Utilities.GeneralWorker import AsyncWorker

from .DataSourceMatchesResourceDeploymentClientProtocol import (
    DataSourceMatchesResourceDeploymentClientProtocol,
)
from .DataSourceMatchesResourceDeploymentProtocol import (
    DataSourceMatchesResourceDeploymentProtocol,
    Match,
    MatchDeploymentConfiguration,
    MatchResourceDeploymentMap,
    PlayerResourceDeploymentMap,
)
from .Events.MatchListUpdatedEvent import MatchListUpdatedEvent


class MatchResourceAssetRetriever(CustomDirectorySearchDataSourceDelegate):
    def __init__(self, core_dependencies_internal_provider: CoreDependenciesInternalProviding):
        self._core_dependencies_internal_provider = core_dependencies_internal_provider
        self._data_source_image_resource_deployer = self._core_dependencies_internal_provider.data_source_image_resource_deployer
        self._data_source_custom_directory_search = CustomDirectorySearchDataSource(
            core_dependencies_internal_provider)
        self._data_source_custom_directory_search.delegate = self
        self._deployment_resource: DeploymentCardResource | None = None

    def retrieve_asset_and_stage_to_deployment_resource(self,
                                                        search_config: SearchConfiguration,
                                                        deployment_resource: DeploymentCardResource, 
                                                        mapping):
        self._deployment_resource = deployment_resource
        def filter_fn(individual_mapping):
            if individual_mapping['Card Name'].strip() == search_config.card_name:
                if 'subtitle' in search_config.metadata:
                    return individual_mapping['Card Subtitle'].strip() == search_config.metadata['subtitle']
                return True # return true for bases without subtitle
            return False
        results = list(filter(filter_fn ,mapping))
        if len(results) > 0:
            mapped_search_config = SearchConfiguration()
            mapped_search_config.card_name = results[0]['Asset Name'].strip()
            self._data_source_custom_directory_search.search(mapped_search_config)

    def ds_completed_search_with_result(self,
                                        ds: CustomDirectorySearchDataSource,
                                        search_configuration: SearchConfiguration,
                                        error: Exception | None) -> None:
        self._data_source_custom_directory_search.select_card_resource_for_card_selection(
            0)

    def ds_did_retrieve_card_resource_for_card_selection(self,
                                                         ds: CustomDirectorySearchDataSource,
                                                         local_resource: LocalCardResource) -> None:
        if self._deployment_resource:
            self._data_source_image_resource_deployer.stage_resource(
                self._deployment_resource, local_resource)


class DataSourceMatchesResourceDeployment(DataSourceMatchesResourceDeploymentProtocol):

    class Keys:
        MATCH_TO_CUSTOM_ASSET_MAP_FILE_KEY = 'matches_card_to_custom_asset_mapper_file'
        MATCH_RESOURCE_DEPLOYMENT_CONFIGURATION_KEY = 'match_resource_deployment_configuration_map'

    def __init__(self,
                 core_dependencies_internal_provider: CoreDependenciesInternalProviding,
                 matches_client: DataSourceMatchesResourceDeploymentClientProtocol):
        self._core_dependencies_internal_provider = core_dependencies_internal_provider
        self._data_source_image_resource_deployer = self._core_dependencies_internal_provider.data_source_image_resource_deployer
        self._configuration_manager = self._core_dependencies_internal_provider.configuration_manager
        self._observation_tower = self._core_dependencies_internal_provider.observation_tower
        self._matches_client = matches_client
        self._async_worker = AsyncWorker()

        self._match_list: list[Match] = []
        self._load_match_deployment_config()
        self._load_match_to_custom_asset_mapper()

    def _load_match_deployment_config(self):
        self._matches_deployment_configuration = MatchDeploymentConfiguration([
        ])
        loaded_match_resource_deployment_config = self._configuration_manager.configuration.configuration_decoded_for_key(
            self.Keys.MATCH_RESOURCE_DEPLOYMENT_CONFIGURATION_KEY, MatchDeploymentConfiguration)
        if loaded_match_resource_deployment_config:
            self._matches_deployment_configuration = loaded_match_resource_deployment_config

    def _load_match_to_custom_asset_mapper(self):
        self._match_to_custom_asset_map = []
        file_path = self._configuration_manager.configuration.configuration_for_key(
            self.match_to_custom_asset_map_file_key)
        try:
            file_path = Path(file_path)
            if file_path.is_file():
                with open(file_path, newline='', encoding='utf-8') as file:
                    reader = csv.DictReader(file)
                    for i, row in enumerate(reader):
                        self._match_to_custom_asset_map.append(row)
        except Exception as e:
            pass

    @property
    def match_to_custom_asset_map_file_key(self) -> str:
        return self.Keys.MATCH_TO_CUSTOM_ASSET_MAP_FILE_KEY

    def reload_custom_asset_map_file(self):
        self._load_match_to_custom_asset_mapper()

    @property
    def match_list(self) -> list[Match]:
        return self._match_list

    def retrieve_matches_list(self, tournament_id: str):
        def completed_with_result(result: list[Match]):
            self._match_list = result
            self._observation_tower.notify(MatchListUpdatedEvent())

        def _runnable_fn():
            return self._matches_client.matches_list_current(tournament_id)
        self._async_worker.run(_runnable_fn, completed_with_result)

    @property
    def matches_deployment_configuration(self) -> MatchDeploymentConfiguration:
        return self._matches_deployment_configuration

    def deployment_string_for_index_path(self, index_path: list[int]) -> str | None:
        if len(index_path) < 3:
            return None

        match_config_index = index_path[0]
        player_config_index = index_path[1]
        card_resource_config_index = index_path[2]

        deployment_file_path_string = self._matches_deployment_configuration.match_resources[
            match_config_index].player_resources[player_config_index].deployment_source_file_paths[card_resource_config_index]

        if deployment_file_path_string is None:
            return None

        return deployment_file_path_string

    def deployment_resource_for_index_path(self, index_path: list[int]) -> DeploymentCardResource | None:
        deployment_file_path_string = self.deployment_string_for_index_path(
            index_path)
        return self._data_source_image_resource_deployer.deployment_resource_for_file_name(deployment_file_path_string)

    def stage_match_resource(self, match_resource: Match, index: int):
        def _deployment_resources_for_player(player: PlayerResourceDeploymentMap) -> list[DeploymentCardResource | None]:
            mapped_resources = [self._data_source_image_resource_deployer.deployment_resource_for_file_name(
                x) for x in player.deployment_source_file_paths]
            return mapped_resources

        def _mapped_deployment_resources(index: int):
            match_resource_deployment_map = self.matches_deployment_configuration.match_resources[
                index]
            mapped_deployment_resources = [_deployment_resources_for_player(
                x) for x in match_resource_deployment_map.player_resources]
            return mapped_deployment_resources

        _match_resource_deployment_map = _mapped_deployment_resources(
            index=index)

        for i, row in enumerate(_match_resource_deployment_map):
            match_deployment_row = row
            competitor_row = match_resource.competitors[i]
            for j, col in enumerate(match_deployment_row):
                match_deployment_resource = col
                resource_search_config = competitor_row.search_config[j]

                asset_retriever = MatchResourceAssetRetriever(
                    self._core_dependencies_internal_provider)
                asset_retriever.retrieve_asset_and_stage_to_deployment_resource(
                    resource_search_config, match_deployment_resource, self._match_to_custom_asset_map)

    def add_new_match_configuration(self):
        # 1v1 two cards
        match_deployment_map = MatchResourceDeploymentMap([
            PlayerResourceDeploymentMap([None, None]),
            PlayerResourceDeploymentMap([None, None])
        ])
        self._matches_deployment_configuration.add_match_deployment_map(
            match_deployment_map)
        self._save_modified_match_configuration()

    def delete_match_configuration(self, index: int):
        self._matches_deployment_configuration.delete_match_deployment_map(
            index)
        self._save_modified_match_configuration()

    def save_deployment_configuration(self, deployment_card_resource: DeploymentCardResource | None, index_path: list[int]):
        if len(index_path) < 3:
            return

        match_config_index = index_path[0]
        player_config_index = index_path[1]
        card_resource_config_index = index_path[2]

        new_value: str | None = None

        if deployment_card_resource:
            new_value = deployment_card_resource.production_resource.file_name_with_ext

        self._matches_deployment_configuration.match_resources[match_config_index].player_resources[
            player_config_index].deployment_source_file_paths[card_resource_config_index] = new_value

        self._save_modified_match_configuration()

    def _save_modified_match_configuration(self):
        mutable_configuration = self._configuration_manager.mutable_configuration()
        mutable_configuration.set_encodable_configuration_for_key(
            self.Keys.MATCH_RESOURCE_DEPLOYMENT_CONFIGURATION_KEY, self._matches_deployment_configuration)
        self._configuration_manager.save_configuration(mutable_configuration)
