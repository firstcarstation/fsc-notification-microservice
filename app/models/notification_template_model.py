import uuid

from sqlalchemy import Column, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.types import DateTime

from app.core.database.base import Base


class NotificationTemplate(Base):
    __tablename__ = "notification_templates"

    template_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    template_key = Column(String(80), nullable=False, unique=True)
    title = Column(Text, nullable=False)
    body = Column(Text, nullable=False)
    updated_at = Column(DateTime(timezone=True), nullable=True, onupdate=func.now())
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

