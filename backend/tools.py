from database import SessionLocal
from models import AppointmentDB


def book_tool(patient_name, doctor_name, date, time):

    db = SessionLocal()

    existing = db.query(AppointmentDB).filter(
        AppointmentDB.doctor_name == doctor_name,
        AppointmentDB.date == date,
        AppointmentDB.time == time
    ).first()

    if existing:
        return "Slot already booked"

    appointment = AppointmentDB(
        patient_name=patient_name,
        doctor_name=doctor_name,
        date=date,
        time=time
    )

    db.add(appointment)

    db.commit()

    return f"Appointment booked with {doctor_name} on {date} at {time}"


def cancel_tool(patient_name):

    db = SessionLocal()

    appointment = db.query(AppointmentDB).filter(
        AppointmentDB.patient_name == patient_name
    ).first()

    if not appointment:
        return "Appointment not found"

    db.delete(appointment)

    db.commit()

    return "Appointment cancelled successfully"