from sqlalchemy import Column, Integer, String
from database import Base

class AppointmentDB(Base):

    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, index=True)

    patient_name = Column(String)
    doctor_name = Column(String)
    date = Column(String)
    time = Column(String)

    language = Column(String, default="English")

    status = Column(String, default="booked")

    conversation_context = Column(String, default="")

    last_message = Column(String, default="")