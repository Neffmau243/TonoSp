from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class EventWriteBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=150)
    slug: str = Field(min_length=1, max_length=160)
    tipo_evento: str = Field(min_length=1, max_length=100)
    description: str | None = None
    fecha_evento: datetime | None = None
    ubicacion: str | None = Field(default=None, max_length=255)
    is_public: bool = True


class EventCreate(EventWriteBase):
    pass


class EventUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=150)
    slug: str | None = Field(default=None, min_length=1, max_length=160)
    tipo_evento: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = None
    fecha_evento: datetime | None = None
    ubicacion: str | None = Field(default=None, max_length=255)
    is_public: bool | None = None


class EventRead(EventWriteBase):
    model_config = ConfigDict(from_attributes=True, extra="forbid")

    id: int
    created_by_admin_id: int | None = None
    guest_count: int = 0
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_model(cls, event, guest_count: int = 0) -> "EventRead":
        return cls.model_validate(
            {
                "id": event.id,
                "name": event.name,
                "slug": event.slug,
                "tipo_evento": event.tipo_evento,
                "description": event.description,
                "fecha_evento": event.fecha_evento,
                "ubicacion": event.ubicacion,
                "is_public": event.is_public,
                "created_by_admin_id": event.created_by_admin_id,
                "guest_count": guest_count,
                "created_at": event.created_at,
                "updated_at": event.updated_at,
            }
        )
