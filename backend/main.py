from fastapi import FastAPI, Depends
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ai_agent import ask_ai
import time
from fastapi import UploadFile, File
from voice_service import speech_to_text, text_to_speech

from fastapi import UploadFile, File

from voice_service import speech_to_text, text_to_speech


from database import SessionLocal, engine
from models import AppointmentDB, Base
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
Base.metadata.create_all(bind=engine)


class Appointment(BaseModel):
    patient_name: str
    doctor_name: str
    date: str
    time: str

@app.get("/")
def home():
    return {
        "message": "Voice AI Agent Backend Running Successfully"
    }

@app.get("/appointments")
def get_appointments():

    db = SessionLocal()

    appointments = db.query(AppointmentDB).all()

    return appointments


@app.post("/book")
def book_appointment(appointment: Appointment):

    db = SessionLocal()

    # conflict checking
    existing_appointment = db.query(AppointmentDB).filter(
        AppointmentDB.doctor_name == appointment.doctor_name,
        AppointmentDB.date == appointment.date,
        AppointmentDB.time == appointment.time
    ).first()

    if existing_appointment:
        return {
            "status": "failed",
            "message": "Slot already booked"
        }

    new_appointment = AppointmentDB(
        patient_name=appointment.patient_name,
        doctor_name=appointment.doctor_name,
        date=appointment.date,
        time=appointment.time
    )

    db.add(new_appointment)

    db.commit()

    db.refresh(new_appointment)

    return {
        "status": "success",
        "message": "Appointment booked successfully"
    }


@app.delete("/cancel")
def cancel_appointment(patient_name: str):

    for appointment in appointments:
        if appointment["patient_name"] == patient_name:
            appointments.remove(appointment)

            return {
                "status": "success",
                "message": "Appointment cancelled successfully"
            }

    return {
        "status": "failed",
        "message": "Appointment not found"
    }


@app.put("/reschedule")
def reschedule_appointment(
    patient_name: str,
    new_date: str,
    new_time: str
):

    for appointment in appointments:

        if appointment["patient_name"] == patient_name:

            # conflict check
            for existing in appointments:
                if (
                    existing["doctor_name"] == appointment["doctor_name"]
                    and existing["date"] == new_date
                    and existing["time"] == new_time
                ):
                    return {
                        "status": "failed",
                        "message": "New slot unavailable"
                    }

            appointment["date"] = new_date
            appointment["time"] = new_time

            return {
                "status": "success",
                "message": "Appointment rescheduled",
                "appointment": appointment
            }

    return {
        "status": "failed",
        "message": "Appointment not found"
    }

class ChatRequest(BaseModel):
    message: str


@app.post("/chat")
def chat_with_ai(chat: ChatRequest):

    start_time = time.time()

    ai_response = ask_ai(chat.message)

    end_time = time.time()

    latency = round((end_time - start_time) * 1000, 2)

    return {
    "user_message": chat.message,
    "ai_response": ai_response,
    "latency_ms": latency
}

@app.post("/voice-chat")
async def voice_chat(audio: UploadFile = File(...)):

    audio_path = audio.filename

    with open(audio_path, "wb") as buffer:
        buffer.write(await audio.read())

    # Convert speech to text
    user_text = speech_to_text(audio_path)

    # AI response
    ai_response = ask_ai(user_text)

    # Convert AI response to speech
    audio_response = text_to_speech(ai_response)

    return {
        "user_text": user_text,
        "ai_response": ai_response,
        "audio_response": audio_response
    }

@app.get("/campaign-reminder")
def campaign_reminder(patient_name: str):

    db = SessionLocal()

    appointment = db.query(AppointmentDB).filter(
        AppointmentDB.patient_name == patient_name
    ).first()

    if not appointment:

        return {
            "status": "failed",
            "message": "No appointment found"
        }

    reminder_message = f"""
    Hello {appointment.patient_name},

    This is a reminder for your appointment with
    {appointment.doctor_name}
    on {appointment.date}
    at {appointment.time}.
    """

    return {
        "status": "success",
        "reminder": reminder_message
    }