from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Appointments(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(Integer, nullable=True)
    family_member_id = Column(Integer, nullable=True)
    doctor_id = Column(Integer, nullable=True)
    slot_start_dt = Column(DateTime, server_default=text_sql("now()"))
    token_number = Column(Integer)
    queue_position = Column(Integer, nullable=True)
    status = Column(String, nullable=True)
    payment_status = Column(String, nullable=True)
    razorpay_order_id = Column(String, nullable=True)
    consultation_notes = Column(String, nullable=True)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    cancelled_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AvailabilitySlots(Base):
    __tablename__ = "availability_slots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    doctor_id = Column(Integer, nullable=True)
    slot_start_dt = Column(DateTime, server_default=text_sql("now()"))
    slot_end_dt = Column(DateTime, server_default=text_sql("now()"))
    is_available = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ChatbotSessions(Base):
    __tablename__ = "chatbot_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(Integer, nullable=True)
    session_start_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    session_end_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    symptoms_text = Column(String, nullable=True)
    suggested_specialty = Column(String, nullable=True)
    is_emergency = Column(Integer, nullable=True)
    conversion_status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Doctors(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    full_name = Column(String)
    specialty = Column(String)
    clinic_name = Column(String, nullable=True)
    location_lat = Column(Float, nullable=True)
    location_lng = Column(Float, nullable=True)
    languages_spoken = Column(String, nullable=True)
    consultation_fee_cents = Column(Integer, nullable=True)
    razorpay_account_id = Column(String, nullable=True)
    rating = Column(Float, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FamilyMembers(Base):
    __tablename__ = "family_members"

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(Integer, nullable=True)
    full_name = Column(String)
    relationship = Column(String, nullable=True)
    birth_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    gender = Column(String, nullable=True)
    abdm_health_id = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class HealthRecords(Base):
    __tablename__ = "health_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(Integer, nullable=True)
    family_member_id = Column(Integer, nullable=True)
    record_type = Column(String)
    file_url = Column(String)
    doctor_name = Column(String, nullable=True)
    recorded_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    shareable_token = Column(String, nullable=True)
    shareable_expires_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    abdm_synced = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NotificationLogs(Base):
    __tablename__ = "notification_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipient_type = Column(String)
    recipient_id = Column(Integer)
    notification_type = Column(String)
    channel = Column(String)
    message_content = Column(String, nullable=True)
    sent_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    delivery_status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Patients(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    phone_number = Column(String)
    full_name = Column(String)
    preferred_language = Column(String, nullable=True)
    abdm_health_id = Column(String, nullable=True)
    city = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Payments(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    appointment_id = Column(Integer, nullable=True)
    amount_cents = Column(Integer)
    currency = Column(String, nullable=True)
    razorpay_payment_id = Column(String, nullable=True)
    status = Column(String, nullable=True)
    paid_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RcaLogs(Base):
    __tablename__ = "rca_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    metric_name = Column(String)
    metric_value = Column(Float, nullable=True)
    baseline_value = Column(Float, nullable=True)
    drop_percentage = Column(Float, nullable=True)
    alert_triggered_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    root_cause = Column(String, nullable=True)
    fix_action = Column(String, nullable=True)
    resolution_status = Column(String, nullable=True)
    resolved_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


