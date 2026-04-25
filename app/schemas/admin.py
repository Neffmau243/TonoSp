from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AdminBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: str = Field(min_length=3, max_length=50)
    full_name: str | None = Field(default=None, max_length=120)
    is_active: bool = True


class AdminCreate(AdminBase):
    password: str = Field(min_length=6, max_length=128)


class AdminUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: str | None = Field(default=None, min_length=3, max_length=50)
    full_name: str | None = Field(default=None, max_length=120)
    is_active: bool | None = None
    password: str | None = Field(default=None, min_length=6, max_length=128)


class AdminRead(AdminBase):
    model_config = ConfigDict(from_attributes=True, extra="forbid")

    id: int
    created_at: datetime
    updated_at: datetime
