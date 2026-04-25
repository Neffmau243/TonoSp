from dataclasses import dataclass

import cloudinary
import cloudinary.uploader

from app.core.config import get_settings
from app.core.exceptions import ConfigurationError


@dataclass
class CloudinaryAsset:
    url: str
    public_id: str


class CloudinaryService:
    def __init__(self) -> None:
        settings = get_settings()
        if not (
            settings.cloudinary_cloud_name
            and settings.cloudinary_api_key
            and settings.cloudinary_api_secret
        ):
            raise ConfigurationError("Cloudinary no esta configurado correctamente.")

        self.base_folder = settings.cloudinary_folder.strip("/") or "chris"
        cloudinary.config(
            cloud_name=settings.cloudinary_cloud_name,
            api_key=settings.cloudinary_api_key,
            api_secret=settings.cloudinary_api_secret,
            secure=True,
        )

    def upload_image(self, file_obj, *, event_id: int) -> CloudinaryAsset:
        result = cloudinary.uploader.upload(
            file_obj,
            folder=f"{self.base_folder}/events/{event_id}",
            resource_type="image",
        )
        return CloudinaryAsset(
            url=result["secure_url"],
            public_id=result["public_id"],
        )

    def delete_image(self, public_id: str) -> None:
        cloudinary.uploader.destroy(public_id, invalidate=True, resource_type="image")
