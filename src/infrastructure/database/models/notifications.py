import uuid
import datetime

from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB

from src.infrastructure.database.session import Base

class NotificationStatus(Base):
    __tablename__ = 'status_notifications'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False, unique=True)
    notification = relationship("Notification", back_populates="status_notifications")

class NotificationType(Base):
    __tablename__ = 'type_notifications'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False, unique=True)
    notification = relationship("Notification", back_populates="type_notifications")


class Notification(Base):
    __tablename__ = 'notifications'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    recipient_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False, index=True)
    sender_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=True)

    type_id = Column(Integer, ForeignKey('type_notifications.id'))
    type = relationship("NotificationType", back_populates="notifications")

    lifecycle_status_id = Column(Integer, ForeignKey('status_notifications.id'))
    lifecycle_status = relationship("NotificationStatus", back_populates="notifications")


    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    payload = Column(JSONB, nullable=False, default={})