from sqlalchemy import Boolean, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.backgrounds import EVENT_BANNER_KIND
from app.core.database import Base
from app.models.mixins import TimestampMixin


class Background(TimestampMixin, Base):
    __tablename__ = "backgrounds"
    __table_args__ = (
        Index("ix_backgrounds_event_id_kind_is_active", "event_id", "kind", "is_active"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(
        ForeignKey("events.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    uploaded_by_admin_id: Mapped[int | None] = mapped_column(
        ForeignKey("admins.id", ondelete="SET NULL"),
        nullable=True,
    )
    kind: Mapped[str] = mapped_column(String(50), default=EVENT_BANNER_KIND, nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    image_url: Mapped[str] = mapped_column(String(500), nullable=False)
    cloudinary_public_id: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    event = relationship("Event", back_populates="backgrounds")
    uploaded_by = relationship("Admin", back_populates="uploaded_backgrounds")
