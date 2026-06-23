from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_family_members(
    request: Request,
    db: Session,
):

    query = db.query(models.FamilyMembers)

    family_members_all = query.all()
    family_members_all = (
        [new_data.to_dict() for new_data in family_members_all]
        if family_members_all
        else family_members_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"family_members_all": family_members_all},
    }
    return res


async def get_family_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FamilyMembers)
    query = query.filter(and_(models.FamilyMembers.id == id))

    family_members_one = query.first()

    family_members_one = (
        (
            family_members_one.to_dict()
            if hasattr(family_members_one, "to_dict")
            else vars(family_members_one)
        )
        if family_members_one
        else family_members_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"family_members_one": family_members_one},
    }
    return res


async def post_family_members(
    request: Request,
    db: Session,
    raw_data: schemas.PostFamilyMembers,
):
    patient_id: Union[int, float] = raw_data.patient_id
    full_name: str = raw_data.full_name
    relationship: str = raw_data.relationship
    birth_date_dt: str = convert_to_datetime(raw_data.birth_date_dt)
    gender: str = raw_data.gender
    abdm_health_id: str = raw_data.abdm_health_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "gender": gender,
        "full_name": full_name,
        "patient_id": patient_id,
        "relationship": relationship,
        "birth_date_dt": birth_date_dt,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "abdm_health_id": abdm_health_id,
    }
    new_family_members = models.FamilyMembers(**record_to_be_added)
    db.add(new_family_members)
    db.commit()
    db.refresh(new_family_members)
    family_members_inserted_record = new_family_members.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"family_members_inserted_record": family_members_inserted_record},
    }
    return res


async def put_family_members_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFamilyMembersId,
):
    id: str = raw_data.id
    patient_id: Union[int, float] = raw_data.patient_id
    full_name: str = raw_data.full_name
    relationship: str = raw_data.relationship
    birth_date_dt: str = convert_to_datetime(raw_data.birth_date_dt)
    gender: str = raw_data.gender
    abdm_health_id: str = raw_data.abdm_health_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.FamilyMembers)
    query = query.filter(and_(models.FamilyMembers.id == id))
    family_members_edited_record = query.first()

    if family_members_edited_record:
        for key, value in {
            "id": id,
            "gender": gender,
            "full_name": full_name,
            "patient_id": patient_id,
            "relationship": relationship,
            "birth_date_dt": birth_date_dt,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "abdm_health_id": abdm_health_id,
        }.items():
            setattr(family_members_edited_record, key, value)

        db.commit()

        db.refresh(family_members_edited_record)

        family_members_edited_record = (
            family_members_edited_record.to_dict()
            if hasattr(family_members_edited_record, "to_dict")
            else vars(family_members_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"family_members_edited_record": family_members_edited_record},
    }
    return res


async def delete_family_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FamilyMembers)
    query = query.filter(and_(models.FamilyMembers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        family_members_deleted = record_to_delete.to_dict()
    else:
        family_members_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"family_members_deleted": family_members_deleted},
    }
    return res


async def get_payments(
    request: Request,
    db: Session,
):

    query = db.query(models.Payments)

    payments_all = query.all()
    payments_all = (
        [new_data.to_dict() for new_data in payments_all]
        if payments_all
        else payments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_all": payments_all},
    }
    return res


async def get_appointments(
    request: Request,
    db: Session,
):

    query = db.query(models.Appointments)

    appointments_all = query.all()
    appointments_all = (
        [new_data.to_dict() for new_data in appointments_all]
        if appointments_all
        else appointments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"appointments_all": appointments_all},
    }
    return res


async def get_notification_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationLogs)

    notification_logs_all = query.all()
    notification_logs_all = (
        [new_data.to_dict() for new_data in notification_logs_all]
        if notification_logs_all
        else notification_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_logs_all": notification_logs_all},
    }
    return res


async def get_appointments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Appointments)
    query = query.filter(and_(models.Appointments.id == id))

    appointments_one = query.first()

    appointments_one = (
        (
            appointments_one.to_dict()
            if hasattr(appointments_one, "to_dict")
            else vars(appointments_one)
        )
        if appointments_one
        else appointments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"appointments_one": appointments_one},
    }
    return res


async def get_notification_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationLogs)
    query = query.filter(and_(models.NotificationLogs.id == id))

    notification_logs_one = query.first()

    notification_logs_one = (
        (
            notification_logs_one.to_dict()
            if hasattr(notification_logs_one, "to_dict")
            else vars(notification_logs_one)
        )
        if notification_logs_one
        else notification_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_logs_one": notification_logs_one},
    }
    return res


async def post_appointments(
    request: Request,
    db: Session,
    raw_data: schemas.PostAppointments,
):
    patient_id: Union[int, float] = raw_data.patient_id
    family_member_id: Union[int, float] = raw_data.family_member_id
    doctor_id: Union[int, float] = raw_data.doctor_id
    slot_start_dt: str = convert_to_datetime(raw_data.slot_start_dt)
    token_number: Union[int, float] = raw_data.token_number
    queue_position: Union[int, float] = raw_data.queue_position
    status: str = raw_data.status
    payment_status: str = raw_data.payment_status
    razorpay_order_id: str = raw_data.razorpay_order_id
    consultation_notes: str = raw_data.consultation_notes
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    cancelled_at_dt: str = convert_to_datetime(raw_data.cancelled_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "doctor_id": doctor_id,
        "patient_id": patient_id,
        "token_number": token_number,
        "created_at_dt": created_at_dt,
        "slot_start_dt": slot_start_dt,
        "updated_at_dt": updated_at_dt,
        "payment_status": payment_status,
        "queue_position": queue_position,
        "cancelled_at_dt": cancelled_at_dt,
        "completed_at_dt": completed_at_dt,
        "family_member_id": family_member_id,
        "razorpay_order_id": razorpay_order_id,
        "consultation_notes": consultation_notes,
    }
    new_appointments = models.Appointments(**record_to_be_added)
    db.add(new_appointments)
    db.commit()
    db.refresh(new_appointments)
    appointments_inserted_record = new_appointments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"appointments_inserted_record": appointments_inserted_record},
    }
    return res


async def get_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))

    payments_one = query.first()

    payments_one = (
        (
            payments_one.to_dict()
            if hasattr(payments_one, "to_dict")
            else vars(payments_one)
        )
        if payments_one
        else payments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_one": payments_one},
    }
    return res


async def post_payments(
    request: Request,
    db: Session,
    raw_data: schemas.PostPayments,
):
    appointment_id: Union[int, float] = raw_data.appointment_id
    amount_cents: Union[int, float] = raw_data.amount_cents
    currency: str = raw_data.currency
    razorpay_payment_id: str = raw_data.razorpay_payment_id
    status: str = raw_data.status
    paid_at_dt: str = convert_to_datetime(raw_data.paid_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "currency": currency,
        "paid_at_dt": paid_at_dt,
        "amount_cents": amount_cents,
        "created_at_dt": created_at_dt,
        "appointment_id": appointment_id,
        "razorpay_payment_id": razorpay_payment_id,
    }
    new_payments = models.Payments(**record_to_be_added)
    db.add(new_payments)
    db.commit()
    db.refresh(new_payments)
    payments_inserted_record = new_payments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_inserted_record": payments_inserted_record},
    }
    return res


async def put_payments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPaymentsId,
):
    id: str = raw_data.id
    appointment_id: Union[int, float] = raw_data.appointment_id
    amount_cents: Union[int, float] = raw_data.amount_cents
    currency: str = raw_data.currency
    razorpay_payment_id: str = raw_data.razorpay_payment_id
    status: str = raw_data.status
    paid_at_dt: str = convert_to_datetime(raw_data.paid_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))
    payments_edited_record = query.first()

    if payments_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "currency": currency,
            "paid_at_dt": paid_at_dt,
            "amount_cents": amount_cents,
            "created_at_dt": created_at_dt,
            "appointment_id": appointment_id,
            "razorpay_payment_id": razorpay_payment_id,
        }.items():
            setattr(payments_edited_record, key, value)

        db.commit()

        db.refresh(payments_edited_record)

        payments_edited_record = (
            payments_edited_record.to_dict()
            if hasattr(payments_edited_record, "to_dict")
            else vars(payments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_edited_record": payments_edited_record},
    }
    return res


async def delete_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        payments_deleted = record_to_delete.to_dict()
    else:
        payments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_deleted": payments_deleted},
    }
    return res


async def post_notification_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationLogs,
):
    recipient_type: str = raw_data.recipient_type
    recipient_id: Union[int, float] = raw_data.recipient_id
    notification_type: str = raw_data.notification_type
    channel: str = raw_data.channel
    message_content: str = raw_data.message_content
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    delivery_status: str = raw_data.delivery_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "channel": channel,
        "sent_at_dt": sent_at_dt,
        "recipient_id": recipient_id,
        "created_at_dt": created_at_dt,
        "recipient_type": recipient_type,
        "delivery_status": delivery_status,
        "message_content": message_content,
        "notification_type": notification_type,
    }
    new_notification_logs = models.NotificationLogs(**record_to_be_added)
    db.add(new_notification_logs)
    db.commit()
    db.refresh(new_notification_logs)
    notification_logs_inserted_record = new_notification_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_logs_inserted_record": notification_logs_inserted_record
        },
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_doctors(
    request: Request,
    db: Session,
):

    query = db.query(models.Doctors)

    doctors_all = query.all()
    doctors_all = (
        [new_data.to_dict() for new_data in doctors_all] if doctors_all else doctors_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doctors_all": doctors_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def get_doctors_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Doctors)
    query = query.filter(and_(models.Doctors.id == id))

    doctors_one = query.first()

    doctors_one = (
        (
            doctors_one.to_dict()
            if hasattr(doctors_one, "to_dict")
            else vars(doctors_one)
        )
        if doctors_one
        else doctors_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doctors_one": doctors_one},
    }
    return res


async def put_appointments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAppointmentsId,
):
    id: str = raw_data.id
    patient_id: Union[int, float] = raw_data.patient_id
    family_member_id: Union[int, float] = raw_data.family_member_id
    doctor_id: Union[int, float] = raw_data.doctor_id
    slot_start_dt: str = convert_to_datetime(raw_data.slot_start_dt)
    token_number: Union[int, float] = raw_data.token_number
    queue_position: Union[int, float] = raw_data.queue_position
    status: str = raw_data.status
    payment_status: str = raw_data.payment_status
    razorpay_order_id: str = raw_data.razorpay_order_id
    consultation_notes: str = raw_data.consultation_notes
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    cancelled_at_dt: str = convert_to_datetime(raw_data.cancelled_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Appointments)
    query = query.filter(and_(models.Appointments.id == id))
    appointments_edited_record = query.first()

    if appointments_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "doctor_id": doctor_id,
            "patient_id": patient_id,
            "token_number": token_number,
            "created_at_dt": created_at_dt,
            "slot_start_dt": slot_start_dt,
            "updated_at_dt": updated_at_dt,
            "payment_status": payment_status,
            "queue_position": queue_position,
            "cancelled_at_dt": cancelled_at_dt,
            "completed_at_dt": completed_at_dt,
            "family_member_id": family_member_id,
            "razorpay_order_id": razorpay_order_id,
            "consultation_notes": consultation_notes,
        }.items():
            setattr(appointments_edited_record, key, value)

        db.commit()

        db.refresh(appointments_edited_record)

        appointments_edited_record = (
            appointments_edited_record.to_dict()
            if hasattr(appointments_edited_record, "to_dict")
            else vars(appointments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"appointments_edited_record": appointments_edited_record},
    }
    return res


async def get_availability_slots(
    request: Request,
    db: Session,
):

    query = db.query(models.AvailabilitySlots)

    availability_slots_all = query.all()
    availability_slots_all = (
        [new_data.to_dict() for new_data in availability_slots_all]
        if availability_slots_all
        else availability_slots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"availability_slots_all": availability_slots_all},
    }
    return res


async def get_health_records(
    request: Request,
    db: Session,
):

    query = db.query(models.HealthRecords)

    health_records_all = query.all()
    health_records_all = (
        [new_data.to_dict() for new_data in health_records_all]
        if health_records_all
        else health_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_records_all": health_records_all},
    }
    return res


async def get_patients(
    request: Request,
    db: Session,
):

    query = db.query(models.Patients)

    patients_all = query.all()
    patients_all = (
        [new_data.to_dict() for new_data in patients_all]
        if patients_all
        else patients_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"patients_all": patients_all},
    }
    return res


async def get_patients_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Patients)
    query = query.filter(and_(models.Patients.id == id))

    patients_one = query.first()

    patients_one = (
        (
            patients_one.to_dict()
            if hasattr(patients_one, "to_dict")
            else vars(patients_one)
        )
        if patients_one
        else patients_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"patients_one": patients_one},
    }
    return res


async def delete_appointments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Appointments)
    query = query.filter(and_(models.Appointments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        appointments_deleted = record_to_delete.to_dict()
    else:
        appointments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"appointments_deleted": appointments_deleted},
    }
    return res


async def get_chatbot_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.ChatbotSessions)

    chatbot_sessions_all = query.all()
    chatbot_sessions_all = (
        [new_data.to_dict() for new_data in chatbot_sessions_all]
        if chatbot_sessions_all
        else chatbot_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chatbot_sessions_all": chatbot_sessions_all},
    }
    return res


async def get_chatbot_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatbotSessions)
    query = query.filter(and_(models.ChatbotSessions.id == id))

    chatbot_sessions_one = query.first()

    chatbot_sessions_one = (
        (
            chatbot_sessions_one.to_dict()
            if hasattr(chatbot_sessions_one, "to_dict")
            else vars(chatbot_sessions_one)
        )
        if chatbot_sessions_one
        else chatbot_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chatbot_sessions_one": chatbot_sessions_one},
    }
    return res


async def post_chatbot_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostChatbotSessions,
):
    patient_id: Union[int, float] = raw_data.patient_id
    session_start_dt: str = convert_to_datetime(raw_data.session_start_dt)
    session_end_dt: str = convert_to_datetime(raw_data.session_end_dt)
    symptoms_text: str = raw_data.symptoms_text
    suggested_specialty: str = raw_data.suggested_specialty
    is_emergency: Union[int, float] = raw_data.is_emergency
    conversion_status: str = raw_data.conversion_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "patient_id": patient_id,
        "is_emergency": is_emergency,
        "created_at_dt": created_at_dt,
        "symptoms_text": symptoms_text,
        "session_end_dt": session_end_dt,
        "session_start_dt": session_start_dt,
        "conversion_status": conversion_status,
        "suggested_specialty": suggested_specialty,
    }
    new_chatbot_sessions = models.ChatbotSessions(**record_to_be_added)
    db.add(new_chatbot_sessions)
    db.commit()
    db.refresh(new_chatbot_sessions)
    chatbot_sessions_inserted_record = new_chatbot_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chatbot_sessions_inserted_record": chatbot_sessions_inserted_record},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzYXZhbGdhdXRhbTEyMzRAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiYmMxYmY1ODg1OWU2NGMxYmIzYjZhNjcyZmZkNDFlOWIiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiU2F2YWxHYXV0YW0iLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODI4MjA2OTYsICJleHBpcnlfdGltZSI6IDE3ODI4MjA2OTZ9iajLrp26mgNWjqSaGMQ25f7wF6HMYWaqEmQjtryX95Zh7lo8tf5VfzsJeuvx96MzCDbL5X481Wv8hqCO4gzHCA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_191e38ec7a6f4341b6345ad5deb647c0",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_doctors(
    request: Request,
    db: Session,
    raw_data: schemas.PostDoctors,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    specialty: str = raw_data.specialty
    clinic_name: str = raw_data.clinic_name
    location_lat: float = raw_data.location_lat
    location_lng: float = raw_data.location_lng
    languages_spoken: str = raw_data.languages_spoken
    consultation_fee_cents: Union[int, float] = raw_data.consultation_fee_cents
    razorpay_account_id: str = raw_data.razorpay_account_id
    rating: float = raw_data.rating
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "rating": rating,
        "user_id": user_id,
        "full_name": full_name,
        "is_active": is_active,
        "specialty": specialty,
        "clinic_name": clinic_name,
        "location_lat": location_lat,
        "location_lng": location_lng,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "languages_spoken": languages_spoken,
        "razorpay_account_id": razorpay_account_id,
        "consultation_fee_cents": consultation_fee_cents,
    }
    new_doctors = models.Doctors(**record_to_be_added)
    db.add(new_doctors)
    db.commit()
    db.refresh(new_doctors)
    doctors_inserted_record = new_doctors.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doctors_inserted_record": doctors_inserted_record},
    }
    return res


async def get_rca_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.RcaLogs)

    rca_logs_all = query.all()
    rca_logs_all = (
        [new_data.to_dict() for new_data in rca_logs_all]
        if rca_logs_all
        else rca_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rca_logs_all": rca_logs_all},
    }
    return res


async def put_doctors_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDoctorsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    specialty: str = raw_data.specialty
    clinic_name: str = raw_data.clinic_name
    location_lat: float = raw_data.location_lat
    location_lng: float = raw_data.location_lng
    languages_spoken: str = raw_data.languages_spoken
    consultation_fee_cents: Union[int, float] = raw_data.consultation_fee_cents
    razorpay_account_id: str = raw_data.razorpay_account_id
    rating: float = raw_data.rating
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Doctors)
    query = query.filter(and_(models.Doctors.id == id))
    doctors_edited_record = query.first()

    if doctors_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "user_id": user_id,
            "full_name": full_name,
            "is_active": is_active,
            "specialty": specialty,
            "clinic_name": clinic_name,
            "location_lat": location_lat,
            "location_lng": location_lng,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "languages_spoken": languages_spoken,
            "razorpay_account_id": razorpay_account_id,
            "consultation_fee_cents": consultation_fee_cents,
        }.items():
            setattr(doctors_edited_record, key, value)

        db.commit()

        db.refresh(doctors_edited_record)

        doctors_edited_record = (
            doctors_edited_record.to_dict()
            if hasattr(doctors_edited_record, "to_dict")
            else vars(doctors_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doctors_edited_record": doctors_edited_record},
    }
    return res


async def get_rca_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RcaLogs)
    query = query.filter(and_(models.RcaLogs.id == id))

    rca_logs_one = query.first()

    rca_logs_one = (
        (
            rca_logs_one.to_dict()
            if hasattr(rca_logs_one, "to_dict")
            else vars(rca_logs_one)
        )
        if rca_logs_one
        else rca_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rca_logs_one": rca_logs_one},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """dWVvNkUo1vk2qAmrLT7TA3QWKd29qEMzv_pEmU8lS4E="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def put_notification_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationLogsId,
):
    id: str = raw_data.id
    recipient_type: str = raw_data.recipient_type
    recipient_id: Union[int, float] = raw_data.recipient_id
    notification_type: str = raw_data.notification_type
    channel: str = raw_data.channel
    message_content: str = raw_data.message_content
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    delivery_status: str = raw_data.delivery_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.NotificationLogs)
    query = query.filter(and_(models.NotificationLogs.id == id))
    notification_logs_edited_record = query.first()

    if notification_logs_edited_record:
        for key, value in {
            "id": id,
            "channel": channel,
            "sent_at_dt": sent_at_dt,
            "recipient_id": recipient_id,
            "created_at_dt": created_at_dt,
            "recipient_type": recipient_type,
            "delivery_status": delivery_status,
            "message_content": message_content,
            "notification_type": notification_type,
        }.items():
            setattr(notification_logs_edited_record, key, value)

        db.commit()

        db.refresh(notification_logs_edited_record)

        notification_logs_edited_record = (
            notification_logs_edited_record.to_dict()
            if hasattr(notification_logs_edited_record, "to_dict")
            else vars(notification_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_logs_edited_record": notification_logs_edited_record},
    }
    return res


async def delete_notification_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationLogs)
    query = query.filter(and_(models.NotificationLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_logs_deleted = record_to_delete.to_dict()
    else:
        notification_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_logs_deleted": notification_logs_deleted},
    }
    return res


async def get_availability_slots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AvailabilitySlots)
    query = query.filter(and_(models.AvailabilitySlots.id == id))

    availability_slots_one = query.first()

    availability_slots_one = (
        (
            availability_slots_one.to_dict()
            if hasattr(availability_slots_one, "to_dict")
            else vars(availability_slots_one)
        )
        if availability_slots_one
        else availability_slots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"availability_slots_one": availability_slots_one},
    }
    return res


async def post_availability_slots(
    request: Request,
    db: Session,
    raw_data: schemas.PostAvailabilitySlots,
):
    doctor_id: Union[int, float] = raw_data.doctor_id
    slot_start_dt: str = convert_to_datetime(raw_data.slot_start_dt)
    slot_end_dt: str = convert_to_datetime(raw_data.slot_end_dt)
    is_available: Union[int, float] = raw_data.is_available
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "doctor_id": doctor_id,
        "slot_end_dt": slot_end_dt,
        "is_available": is_available,
        "created_at_dt": created_at_dt,
        "slot_start_dt": slot_start_dt,
    }
    new_availability_slots = models.AvailabilitySlots(**record_to_be_added)
    db.add(new_availability_slots)
    db.commit()
    db.refresh(new_availability_slots)
    availability_slots_inserted_record = new_availability_slots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "availability_slots_inserted_record": availability_slots_inserted_record
        },
    }
    return res


async def put_availability_slots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAvailabilitySlotsId,
):
    id: str = raw_data.id
    doctor_id: Union[int, float] = raw_data.doctor_id
    slot_start_dt: str = convert_to_datetime(raw_data.slot_start_dt)
    slot_end_dt: str = convert_to_datetime(raw_data.slot_end_dt)
    is_available: Union[int, float] = raw_data.is_available
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AvailabilitySlots)
    query = query.filter(and_(models.AvailabilitySlots.id == id))
    availability_slots_edited_record = query.first()

    if availability_slots_edited_record:
        for key, value in {
            "id": id,
            "doctor_id": doctor_id,
            "slot_end_dt": slot_end_dt,
            "is_available": is_available,
            "created_at_dt": created_at_dt,
            "slot_start_dt": slot_start_dt,
        }.items():
            setattr(availability_slots_edited_record, key, value)

        db.commit()

        db.refresh(availability_slots_edited_record)

        availability_slots_edited_record = (
            availability_slots_edited_record.to_dict()
            if hasattr(availability_slots_edited_record, "to_dict")
            else vars(availability_slots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"availability_slots_edited_record": availability_slots_edited_record},
    }
    return res


async def delete_availability_slots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AvailabilitySlots)
    query = query.filter(and_(models.AvailabilitySlots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        availability_slots_deleted = record_to_delete.to_dict()
    else:
        availability_slots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"availability_slots_deleted": availability_slots_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """dWVvNkUo1vk2qAmrLT7TA3QWKd29qEMzv_pEmU8lS4E="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_patients(
    request: Request,
    db: Session,
    raw_data: schemas.PostPatients,
):
    user_id: Union[int, float] = raw_data.user_id
    phone_number: str = raw_data.phone_number
    full_name: str = raw_data.full_name
    preferred_language: str = raw_data.preferred_language
    abdm_health_id: str = raw_data.abdm_health_id
    city: str = raw_data.city
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "city": city,
        "user_id": user_id,
        "full_name": full_name,
        "phone_number": phone_number,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "abdm_health_id": abdm_health_id,
        "preferred_language": preferred_language,
    }
    new_patients = models.Patients(**record_to_be_added)
    db.add(new_patients)
    db.commit()
    db.refresh(new_patients)
    patients_inserted_record = new_patients.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"patients_inserted_record": patients_inserted_record},
    }
    return res


async def put_patients_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPatientsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    phone_number: str = raw_data.phone_number
    full_name: str = raw_data.full_name
    preferred_language: str = raw_data.preferred_language
    abdm_health_id: str = raw_data.abdm_health_id
    city: str = raw_data.city
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Patients)
    query = query.filter(and_(models.Patients.id == id))
    patients_edited_record = query.first()

    if patients_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "user_id": user_id,
            "full_name": full_name,
            "phone_number": phone_number,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "abdm_health_id": abdm_health_id,
            "preferred_language": preferred_language,
        }.items():
            setattr(patients_edited_record, key, value)

        db.commit()

        db.refresh(patients_edited_record)

        patients_edited_record = (
            patients_edited_record.to_dict()
            if hasattr(patients_edited_record, "to_dict")
            else vars(patients_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"patients_edited_record": patients_edited_record},
    }
    return res


async def delete_patients_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Patients)
    query = query.filter(and_(models.Patients.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        patients_deleted = record_to_delete.to_dict()
    else:
        patients_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"patients_deleted": patients_deleted},
    }
    return res


async def get_health_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HealthRecords)
    query = query.filter(and_(models.HealthRecords.id == id))

    health_records_one = query.first()

    health_records_one = (
        (
            health_records_one.to_dict()
            if hasattr(health_records_one, "to_dict")
            else vars(health_records_one)
        )
        if health_records_one
        else health_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_records_one": health_records_one},
    }
    return res


async def post_health_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostHealthRecords,
):
    patient_id: Union[int, float] = raw_data.patient_id
    family_member_id: Union[int, float] = raw_data.family_member_id
    record_type: str = raw_data.record_type
    file_url: str = raw_data.file_url
    doctor_name: str = raw_data.doctor_name
    recorded_date_dt: str = convert_to_datetime(raw_data.recorded_date_dt)
    shareable_token: str = raw_data.shareable_token
    shareable_expires_at_dt: str = convert_to_datetime(raw_data.shareable_expires_at_dt)
    abdm_synced: Union[int, float] = raw_data.abdm_synced
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "file_url": file_url,
        "patient_id": patient_id,
        "abdm_synced": abdm_synced,
        "doctor_name": doctor_name,
        "record_type": record_type,
        "created_at_dt": created_at_dt,
        "shareable_token": shareable_token,
        "family_member_id": family_member_id,
        "recorded_date_dt": recorded_date_dt,
        "shareable_expires_at_dt": shareable_expires_at_dt,
    }
    new_health_records = models.HealthRecords(**record_to_be_added)
    db.add(new_health_records)
    db.commit()
    db.refresh(new_health_records)
    health_records_inserted_record = new_health_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_records_inserted_record": health_records_inserted_record},
    }
    return res


async def put_health_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHealthRecordsId,
):
    id: str = raw_data.id
    patient_id: Union[int, float] = raw_data.patient_id
    family_member_id: Union[int, float] = raw_data.family_member_id
    record_type: str = raw_data.record_type
    file_url: str = raw_data.file_url
    doctor_name: str = raw_data.doctor_name
    recorded_date_dt: str = convert_to_datetime(raw_data.recorded_date_dt)
    shareable_token: str = raw_data.shareable_token
    shareable_expires_at_dt: str = convert_to_datetime(raw_data.shareable_expires_at_dt)
    abdm_synced: Union[int, float] = raw_data.abdm_synced
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.HealthRecords)
    query = query.filter(and_(models.HealthRecords.id == id))
    health_records_edited_record = query.first()

    if health_records_edited_record:
        for key, value in {
            "id": id,
            "file_url": file_url,
            "patient_id": patient_id,
            "abdm_synced": abdm_synced,
            "doctor_name": doctor_name,
            "record_type": record_type,
            "created_at_dt": created_at_dt,
            "shareable_token": shareable_token,
            "family_member_id": family_member_id,
            "recorded_date_dt": recorded_date_dt,
            "shareable_expires_at_dt": shareable_expires_at_dt,
        }.items():
            setattr(health_records_edited_record, key, value)

        db.commit()

        db.refresh(health_records_edited_record)

        health_records_edited_record = (
            health_records_edited_record.to_dict()
            if hasattr(health_records_edited_record, "to_dict")
            else vars(health_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_records_edited_record": health_records_edited_record},
    }
    return res


async def delete_health_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HealthRecords)
    query = query.filter(and_(models.HealthRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        health_records_deleted = record_to_delete.to_dict()
    else:
        health_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"health_records_deleted": health_records_deleted},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def delete_doctors_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Doctors)
    query = query.filter(and_(models.Doctors.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        doctors_deleted = record_to_delete.to_dict()
    else:
        doctors_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"doctors_deleted": doctors_deleted},
    }
    return res


async def post_rca_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostRcaLogs,
):
    metric_name: str = raw_data.metric_name
    metric_value: float = raw_data.metric_value
    baseline_value: float = raw_data.baseline_value
    drop_percentage: float = raw_data.drop_percentage
    alert_triggered_at_dt: str = convert_to_datetime(raw_data.alert_triggered_at_dt)
    root_cause: str = raw_data.root_cause
    fix_action: str = raw_data.fix_action
    resolution_status: str = raw_data.resolution_status
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "fix_action": fix_action,
        "root_cause": root_cause,
        "metric_name": metric_name,
        "metric_value": metric_value,
        "created_at_dt": created_at_dt,
        "baseline_value": baseline_value,
        "resolved_at_dt": resolved_at_dt,
        "drop_percentage": drop_percentage,
        "resolution_status": resolution_status,
        "alert_triggered_at_dt": alert_triggered_at_dt,
    }
    new_rca_logs = models.RcaLogs(**record_to_be_added)
    db.add(new_rca_logs)
    db.commit()
    db.refresh(new_rca_logs)
    rca_logs_inserted_record = new_rca_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rca_logs_inserted_record": rca_logs_inserted_record},
    }
    return res


async def put_rca_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRcaLogsId,
):
    id: str = raw_data.id
    metric_name: str = raw_data.metric_name
    metric_value: float = raw_data.metric_value
    baseline_value: float = raw_data.baseline_value
    drop_percentage: float = raw_data.drop_percentage
    alert_triggered_at_dt: str = convert_to_datetime(raw_data.alert_triggered_at_dt)
    root_cause: str = raw_data.root_cause
    fix_action: str = raw_data.fix_action
    resolution_status: str = raw_data.resolution_status
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.RcaLogs)
    query = query.filter(and_(models.RcaLogs.id == id))
    rca_logs_edited_record = query.first()

    if rca_logs_edited_record:
        for key, value in {
            "id": id,
            "fix_action": fix_action,
            "root_cause": root_cause,
            "metric_name": metric_name,
            "metric_value": metric_value,
            "created_at_dt": created_at_dt,
            "baseline_value": baseline_value,
            "resolved_at_dt": resolved_at_dt,
            "drop_percentage": drop_percentage,
            "resolution_status": resolution_status,
            "alert_triggered_at_dt": alert_triggered_at_dt,
        }.items():
            setattr(rca_logs_edited_record, key, value)

        db.commit()

        db.refresh(rca_logs_edited_record)

        rca_logs_edited_record = (
            rca_logs_edited_record.to_dict()
            if hasattr(rca_logs_edited_record, "to_dict")
            else vars(rca_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rca_logs_edited_record": rca_logs_edited_record},
    }
    return res


async def delete_rca_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RcaLogs)
    query = query.filter(and_(models.RcaLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        rca_logs_deleted = record_to_delete.to_dict()
    else:
        rca_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rca_logs_deleted": rca_logs_deleted},
    }
    return res


async def put_chatbot_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChatbotSessionsId,
):
    id: str = raw_data.id
    patient_id: Union[int, float] = raw_data.patient_id
    session_start_dt: str = convert_to_datetime(raw_data.session_start_dt)
    session_end_dt: str = convert_to_datetime(raw_data.session_end_dt)
    symptoms_text: str = raw_data.symptoms_text
    suggested_specialty: str = raw_data.suggested_specialty
    is_emergency: Union[int, float] = raw_data.is_emergency
    conversion_status: str = raw_data.conversion_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ChatbotSessions)
    query = query.filter(and_(models.ChatbotSessions.id == id))
    chatbot_sessions_edited_record = query.first()

    if chatbot_sessions_edited_record:
        for key, value in {
            "id": id,
            "patient_id": patient_id,
            "is_emergency": is_emergency,
            "created_at_dt": created_at_dt,
            "symptoms_text": symptoms_text,
            "session_end_dt": session_end_dt,
            "session_start_dt": session_start_dt,
            "conversion_status": conversion_status,
            "suggested_specialty": suggested_specialty,
        }.items():
            setattr(chatbot_sessions_edited_record, key, value)

        db.commit()

        db.refresh(chatbot_sessions_edited_record)

        chatbot_sessions_edited_record = (
            chatbot_sessions_edited_record.to_dict()
            if hasattr(chatbot_sessions_edited_record, "to_dict")
            else vars(chatbot_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chatbot_sessions_edited_record": chatbot_sessions_edited_record},
    }
    return res


async def delete_chatbot_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatbotSessions)
    query = query.filter(and_(models.ChatbotSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chatbot_sessions_deleted = record_to_delete.to_dict()
    else:
        chatbot_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chatbot_sessions_deleted": chatbot_sessions_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """dWVvNkUo1vk2qAmrLT7TA3QWKd29qEMzv_pEmU8lS4E=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
