from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Appointments(BaseModel):
    patient_id: Optional[Union[int, float]]=None
    family_member_id: Optional[Union[int, float]]=None
    doctor_id: Optional[Union[int, float]]=None
    slot_start_dt: Any
    token_number: int
    queue_position: Optional[Union[int, float]]=None
    status: Optional[str]=None
    payment_status: Optional[str]=None
    razorpay_order_id: Optional[str]=None
    consultation_notes: Optional[str]=None
    completed_at_dt: Optional[Any]=None
    cancelled_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAppointments(BaseModel):
    patient_id: Optional[Union[int, float]]=None
    family_member_id: Optional[Union[int, float]]=None
    doctor_id: Optional[Union[int, float]]=None
    slot_start_dt: Any
    token_number: int
    queue_position: Optional[Union[int, float]]=None
    status: Optional[str]=None
    payment_status: Optional[str]=None
    razorpay_order_id: Optional[str]=None
    consultation_notes: Optional[str]=None
    completed_at_dt: Optional[Any]=None
    cancelled_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AvailabilitySlots(BaseModel):
    doctor_id: Optional[Union[int, float]]=None
    slot_start_dt: Any
    slot_end_dt: Any
    is_available: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadAvailabilitySlots(BaseModel):
    doctor_id: Optional[Union[int, float]]=None
    slot_start_dt: Any
    slot_end_dt: Any
    is_available: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ChatbotSessions(BaseModel):
    patient_id: Optional[Union[int, float]]=None
    session_start_dt: Optional[Any]=None
    session_end_dt: Optional[Any]=None
    symptoms_text: Optional[str]=None
    suggested_specialty: Optional[str]=None
    is_emergency: Optional[Union[int, float]]=None
    conversion_status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadChatbotSessions(BaseModel):
    patient_id: Optional[Union[int, float]]=None
    session_start_dt: Optional[Any]=None
    session_end_dt: Optional[Any]=None
    symptoms_text: Optional[str]=None
    suggested_specialty: Optional[str]=None
    is_emergency: Optional[Union[int, float]]=None
    conversion_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Doctors(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: str
    specialty: str
    clinic_name: Optional[str]=None
    location_lat: Optional[float]=None
    location_lng: Optional[float]=None
    languages_spoken: Optional[str]=None
    consultation_fee_cents: Optional[Union[int, float]]=None
    razorpay_account_id: Optional[str]=None
    rating: Optional[float]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadDoctors(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: str
    specialty: str
    clinic_name: Optional[str]=None
    location_lat: Optional[float]=None
    location_lng: Optional[float]=None
    languages_spoken: Optional[str]=None
    consultation_fee_cents: Optional[Union[int, float]]=None
    razorpay_account_id: Optional[str]=None
    rating: Optional[float]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FamilyMembers(BaseModel):
    patient_id: Optional[Union[int, float]]=None
    full_name: str
    relationship: Optional[str]=None
    birth_date_dt: Optional[Any]=None
    gender: Optional[str]=None
    abdm_health_id: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadFamilyMembers(BaseModel):
    patient_id: Optional[Union[int, float]]=None
    full_name: str
    relationship: Optional[str]=None
    birth_date_dt: Optional[Any]=None
    gender: Optional[str]=None
    abdm_health_id: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class HealthRecords(BaseModel):
    patient_id: Optional[Union[int, float]]=None
    family_member_id: Optional[Union[int, float]]=None
    record_type: str
    file_url: str
    doctor_name: Optional[str]=None
    recorded_date_dt: Optional[Any]=None
    shareable_token: Optional[str]=None
    shareable_expires_at_dt: Optional[Any]=None
    abdm_synced: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadHealthRecords(BaseModel):
    patient_id: Optional[Union[int, float]]=None
    family_member_id: Optional[Union[int, float]]=None
    record_type: str
    file_url: str
    doctor_name: Optional[str]=None
    recorded_date_dt: Optional[Any]=None
    shareable_token: Optional[str]=None
    shareable_expires_at_dt: Optional[Any]=None
    abdm_synced: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationLogs(BaseModel):
    recipient_type: str
    recipient_id: int
    notification_type: str
    channel: str
    message_content: Optional[str]=None
    sent_at_dt: Optional[Any]=None
    delivery_status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadNotificationLogs(BaseModel):
    recipient_type: str
    recipient_id: int
    notification_type: str
    channel: str
    message_content: Optional[str]=None
    sent_at_dt: Optional[Any]=None
    delivery_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Patients(BaseModel):
    user_id: Optional[Union[int, float]]=None
    phone_number: str
    full_name: str
    preferred_language: Optional[str]=None
    abdm_health_id: Optional[str]=None
    city: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPatients(BaseModel):
    user_id: Optional[Union[int, float]]=None
    phone_number: str
    full_name: str
    preferred_language: Optional[str]=None
    abdm_health_id: Optional[str]=None
    city: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Payments(BaseModel):
    appointment_id: Optional[Union[int, float]]=None
    amount_cents: int
    currency: Optional[str]=None
    razorpay_payment_id: Optional[str]=None
    status: Optional[str]=None
    paid_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadPayments(BaseModel):
    appointment_id: Optional[Union[int, float]]=None
    amount_cents: int
    currency: Optional[str]=None
    razorpay_payment_id: Optional[str]=None
    status: Optional[str]=None
    paid_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RcaLogs(BaseModel):
    metric_name: str
    metric_value: Optional[float]=None
    baseline_value: Optional[float]=None
    drop_percentage: Optional[float]=None
    alert_triggered_at_dt: Optional[Any]=None
    root_cause: Optional[str]=None
    fix_action: Optional[str]=None
    resolution_status: Optional[str]=None
    resolved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadRcaLogs(BaseModel):
    metric_name: str
    metric_value: Optional[float]=None
    baseline_value: Optional[float]=None
    drop_percentage: Optional[float]=None
    alert_triggered_at_dt: Optional[Any]=None
    root_cause: Optional[str]=None
    fix_action: Optional[str]=None
    resolution_status: Optional[str]=None
    resolved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostFamilyMembers(BaseModel):
    patient_id: Optional[Union[int, float]]=None
    full_name: str = Field(..., max_length=100)
    relationship: Optional[str]=None
    birth_date_dt: Optional[str]=None
    gender: Optional[str]=None
    abdm_health_id: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFamilyMembersId(BaseModel):
    id: str = Field(..., max_length=100)
    patient_id: Optional[Union[int, float]]=None
    full_name: str = Field(..., max_length=100)
    relationship: Optional[str]=None
    birth_date_dt: Optional[str]=None
    gender: Optional[str]=None
    abdm_health_id: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAppointments(BaseModel):
    patient_id: Optional[Union[int, float]]=None
    family_member_id: Optional[Union[int, float]]=None
    doctor_id: Optional[Union[int, float]]=None
    slot_start_dt: str = Field(..., max_length=100)
    token_number: Union[int, float] = Field(...)
    queue_position: Optional[Union[int, float]]=None
    status: Optional[str]=None
    payment_status: Optional[str]=None
    razorpay_order_id: Optional[str]=None
    consultation_notes: Optional[str]=None
    completed_at_dt: Optional[str]=None
    cancelled_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPayments(BaseModel):
    appointment_id: Optional[Union[int, float]]=None
    amount_cents: Union[int, float] = Field(...)
    currency: Optional[str]=None
    razorpay_payment_id: Optional[str]=None
    status: Optional[str]=None
    paid_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPaymentsId(BaseModel):
    id: str = Field(..., max_length=100)
    appointment_id: Optional[Union[int, float]]=None
    amount_cents: Union[int, float] = Field(...)
    currency: Optional[str]=None
    razorpay_payment_id: Optional[str]=None
    status: Optional[str]=None
    paid_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotificationLogs(BaseModel):
    recipient_type: str = Field(..., max_length=20)
    recipient_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    channel: str = Field(..., max_length=20)
    message_content: Optional[str]=None
    sent_at_dt: Optional[str]=None
    delivery_status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAppointmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    patient_id: Optional[Union[int, float]]=None
    family_member_id: Optional[Union[int, float]]=None
    doctor_id: Optional[Union[int, float]]=None
    slot_start_dt: str = Field(..., max_length=100)
    token_number: Union[int, float] = Field(...)
    queue_position: Optional[Union[int, float]]=None
    status: Optional[str]=None
    payment_status: Optional[str]=None
    razorpay_order_id: Optional[str]=None
    consultation_notes: Optional[str]=None
    completed_at_dt: Optional[str]=None
    cancelled_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChatbotSessions(BaseModel):
    patient_id: Optional[Union[int, float]]=None
    session_start_dt: Optional[str]=None
    session_end_dt: Optional[str]=None
    symptoms_text: Optional[str]=None
    suggested_specialty: Optional[str]=None
    is_emergency: Optional[Union[int, float]]=None
    conversion_status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDoctors(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: str = Field(..., max_length=100)
    specialty: str = Field(..., max_length=100)
    clinic_name: Optional[str]=None
    location_lat: Optional[Any]=None
    location_lng: Optional[Any]=None
    languages_spoken: Optional[str]=None
    consultation_fee_cents: Optional[Union[int, float]]=None
    razorpay_account_id: Optional[str]=None
    rating: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDoctorsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    full_name: str = Field(..., max_length=100)
    specialty: str = Field(..., max_length=100)
    clinic_name: Optional[str]=None
    location_lat: Optional[Any]=None
    location_lng: Optional[Any]=None
    languages_spoken: Optional[str]=None
    consultation_fee_cents: Optional[Union[int, float]]=None
    razorpay_account_id: Optional[str]=None
    rating: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutNotificationLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    recipient_type: str = Field(..., max_length=20)
    recipient_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    channel: str = Field(..., max_length=20)
    message_content: Optional[str]=None
    sent_at_dt: Optional[str]=None
    delivery_status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAvailabilitySlots(BaseModel):
    doctor_id: Optional[Union[int, float]]=None
    slot_start_dt: str = Field(..., max_length=100)
    slot_end_dt: str = Field(..., max_length=100)
    is_available: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAvailabilitySlotsId(BaseModel):
    id: str = Field(..., max_length=100)
    doctor_id: Optional[Union[int, float]]=None
    slot_start_dt: str = Field(..., max_length=100)
    slot_end_dt: str = Field(..., max_length=100)
    is_available: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPatients(BaseModel):
    user_id: Optional[Union[int, float]]=None
    phone_number: str = Field(..., max_length=20)
    full_name: str = Field(..., max_length=100)
    preferred_language: Optional[str]=None
    abdm_health_id: Optional[str]=None
    city: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPatientsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    phone_number: str = Field(..., max_length=20)
    full_name: str = Field(..., max_length=100)
    preferred_language: Optional[str]=None
    abdm_health_id: Optional[str]=None
    city: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostHealthRecords(BaseModel):
    patient_id: Optional[Union[int, float]]=None
    family_member_id: Optional[Union[int, float]]=None
    record_type: str = Field(..., max_length=50)
    file_url: str = Field(..., max_length=100)
    doctor_name: Optional[str]=None
    recorded_date_dt: Optional[str]=None
    shareable_token: Optional[str]=None
    shareable_expires_at_dt: Optional[str]=None
    abdm_synced: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHealthRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    patient_id: Optional[Union[int, float]]=None
    family_member_id: Optional[Union[int, float]]=None
    record_type: str = Field(..., max_length=50)
    file_url: str = Field(..., max_length=100)
    doctor_name: Optional[str]=None
    recorded_date_dt: Optional[str]=None
    shareable_token: Optional[str]=None
    shareable_expires_at_dt: Optional[str]=None
    abdm_synced: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostRcaLogs(BaseModel):
    metric_name: str = Field(..., max_length=100)
    metric_value: Optional[Any]=None
    baseline_value: Optional[Any]=None
    drop_percentage: Optional[Any]=None
    alert_triggered_at_dt: Optional[str]=None
    root_cause: Optional[str]=None
    fix_action: Optional[str]=None
    resolution_status: Optional[str]=None
    resolved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRcaLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    metric_name: str = Field(..., max_length=100)
    metric_value: Optional[Any]=None
    baseline_value: Optional[Any]=None
    drop_percentage: Optional[Any]=None
    alert_triggered_at_dt: Optional[str]=None
    root_cause: Optional[str]=None
    fix_action: Optional[str]=None
    resolution_status: Optional[str]=None
    resolved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChatbotSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    patient_id: Optional[Union[int, float]]=None
    session_start_dt: Optional[str]=None
    session_end_dt: Optional[str]=None
    symptoms_text: Optional[str]=None
    suggested_specialty: Optional[str]=None
    is_emergency: Optional[Union[int, float]]=None
    conversion_status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetFamilyMembersIdQueryParams(BaseModel):
    """Query parameter validation for get_family_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFamilyMembersIdQueryParams(BaseModel):
    """Query parameter validation for delete_family_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAppointmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_appointments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPaymentsIdQueryParams(BaseModel):
    """Query parameter validation for get_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePaymentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDoctorsIdQueryParams(BaseModel):
    """Query parameter validation for get_doctors_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPatientsIdQueryParams(BaseModel):
    """Query parameter validation for get_patients_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAppointmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_appointments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChatbotSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_chatbot_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRcaLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_rca_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAvailabilitySlotsIdQueryParams(BaseModel):
    """Query parameter validation for get_availability_slots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAvailabilitySlotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_availability_slots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePatientsIdQueryParams(BaseModel):
    """Query parameter validation for delete_patients_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHealthRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_health_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHealthRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_health_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDoctorsIdQueryParams(BaseModel):
    """Query parameter validation for delete_doctors_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRcaLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_rca_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChatbotSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_chatbot_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
