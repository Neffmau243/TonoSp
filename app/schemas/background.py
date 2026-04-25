from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.core.backgrounds import EVENT_BANNER_KIND, INVITATION_BANNER_KIND

BackgroundKind = Literal[EVENT_BANNER_KIND, INVITATION_BANNER_KIND]


class BackgroundUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=150)
    is_active: bool | None = None


class BackgroundRead(BaseModel):
    model_config = ConfigDict(from_attributes=True, extra="forbid")

    id: int
    event_id: int
    uploaded_by_admin_id: int | None
    kind: BackgroundKind
    name: str
    image_url: str
    cloudinary_public_id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
