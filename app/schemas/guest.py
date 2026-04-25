from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class GuestBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: int
    nombre: str = Field(min_length=1, max_length=100)
    apellido: str = Field(min_length=1, max_length=100)
    fecha_nacimiento: date
    numero: str = Field(min_length=7, max_length=30)
    genero: str = Field(min_length=1, max_length=20)
    dni: str = Field(min_length=6, max_length=20)


class GuestCreate(GuestBase):
    pass


class GuestUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: int | None = None
    nombre: str | None = Field(default=None, min_length=1, max_length=100)
    apellido: str | None = Field(default=None, min_length=1, max_length=100)
    fecha_nacimiento: date | None = None
    numero: str | None = Field(default=None, min_length=7, max_length=30)
    genero: str | None = Field(default=None, min_length=1, max_length=20)
    dni: str | None = Field(default=None, min_length=6, max_length=20)
    ticket_url: str | None = Field(default=None, max_length=500)


class GuestRead(GuestBase):
    model_config = ConfigDict(from_attributes=True, extra="forbid")

    id: int
    ticket_code: str | None
    ticket_url: str | None
    registered_at: datetime
