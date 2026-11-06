from typing import Callable, List, Optional

from PIL import Image

from AppCore.Models import LocalCardResource


class ImageResourceProcessorProtocol:
    def async_store_local_resource(self, local_resource: LocalCardResource, retry: bool = False, is_async: bool = True) -> None:
        raise NotImplementedError

    def async_store_local_resources_multi(self, local_resources: List[LocalCardResource], completed: Callable[[], None]) -> None:
        raise NotImplementedError

    def rotate_and_save_resource(self, local_resource: LocalCardResource, angle: float) -> None:
        raise NotImplementedError

    def regenerate_resource_preview(self, local_resource: LocalCardResource) -> None:
        raise NotImplementedError

    def down_scale_image(self, original_img: Image.Image, max_size: float) -> Image.Image:
        raise NotImplementedError

    def generate_placeholder(self, local_resource: LocalCardResource, placeholder_image_path: Optional[str]) -> None:
        raise NotImplementedError


class ImageResourceProcessorProviding:
    @property
    def image_resource_processor(self) -> ImageResourceProcessorProtocol:
        raise NotImplementedError
