from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.guest import GuestRead


class PublicGuestCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nombre: str = Field(min_length=1, max_length=100)
    apellido: str = Field(min_length=1, max_length=100)
    fecha_nacimiento: date
    numero: str = Field(min_length=7, max_length=30)
    genero: str = Field(min_length=1, max_length=20)
    dni: str = Field(min_length=6, max_length=20)


class PublicEventRead(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: int
    name: str
    slug: str
    tipo_evento: str
    description: str | None
    fecha_evento: datetime | None
    ubicacion: str | None
    background_image_url: str | None
    invitation_image_url: str | None


class PublicRegistrationRead(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event: PublicEventRead
    guest: GuestRead
