# ==============================================================================
# ASTRO HEALTH - BACKEND MODELS MODULE
# SQLAlchemy Models for Astronauts, Health Vitals, Radiation, Self-Exams & Tasks
# ==============================================================================

import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Astronaut(Base):
    __tablename__ = "astronauts"

    id = Column(Integer, primary_key=True, index=True)
    astronaut_id = Column(String(50), unique=True, index=True, default="ASTRO-7702-EXP8")
    call_sign = Column(String(50), default="Ares Commander")
    full_name = Column(String(100), default="Dr. Alexander Cole")
    email = Column(String(100), unique=True, index=True)
    age = Column(Integer, default=38)
    mission_name = Column(String(100), default="Artemis VII - Mars Transit Mission")
    mission_duration = Column(String(50), default="Day 42 of 180 Days")
    mission_location = Column(String(100), default="Mars Transit Vehicle (MTV-1)")
    blood_group = Column(String(10), default="O Positive (Rh+)")
    
    # Baseline Health Measurements (1-G Ground Baseline)
    baseline_hr = Column(Integer, default=62)
    baseline_bp_sys = Column(Integer, default=118)
    baseline_bp_dia = Column(Integer, default=76)
    baseline_spo2 = Column(Float, default=99.0)
    baseline_bmd_tscore = Column(Float, default=0.1)
    medical_history = Column(Text, default="No known drug allergies. Mild space motion sickness on Sol 1 resolved.")

    vitals = relationship("HealthMetric", back_populates="astronaut")
    radiation_logs = relationship("RadiationLog", back_populates="astronaut")
    self_exams = relationship("SelfExamRecord", back_populates="astronaut")


class HealthMetric(Base):
    __tablename__ = "health_metrics"

    id = Column(Integer, primary_key=True, index=True)
    astronaut_id = Column(Integer, ForeignKey("astronauts.id"))
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    sol = Column(Integer, default=42)
    heart_rate = Column(Integer, nullable=False)
    bp_systolic = Column(Integer, nullable=False)
    bp_diastolic = Column(Integer, nullable=False)
    hrv_rmssd = Column(Float, default=52.0)
    spo2 = Column(Float, default=98.5)
    body_temp = Column(Float, default=36.7)
    blood_glucose = Column(Float, default=92.0)
    status = Column(String(20), default="NOMINAL") # NOMINAL, CAUTION, CRITICAL
    context = Column(String(50), default="Resting / Baseline")

    astronaut = relationship("Astronaut", back_populates="vitals")


class RadiationLog(Base):
    __tablename__ = "radiation_logs"

    id = Column(Integer, primary_key=True, index=True)
    astronaut_id = Column(Integer, ForeignKey("astronauts.id"))
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    daily_dose_msv = Column(Float, default=0.64)
    cumulative_dose_msv = Column(Float, default=42.8)
    solar_particle_alert = Column(String(20), default="NORMAL") # NORMAL, ELEVATED, SHELTER_ALARM

    astronaut = relationship("Astronaut", back_populates="radiation_logs")


class SelfExamRecord(Base):
    __tablename__ = "self_exam_records"

    id = Column(Integer, primary_key=True, index=True)
    astronaut_id = Column(Integer, ForeignKey("astronauts.id"))
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    exam_type = Column(String(50)) # ULTRASOUND_IJV, SANS_VISION, SYMPTOM_CHECK
    findings = Column(Text)
    severity = Column(String(20), default="NORMAL") # NORMAL, MILD, MODERATE, URGENT
    notes = Column(Text, nullable=True)

    astronaut = relationship("Astronaut", back_populates="self_exams")


class RoutineTask(Base):
    __tablename__ = "routine_tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100))
    time_utc = Column(String(20))
    category = Column(String(50)) # VITALS, EXERCISE, HYDRATION, SLEEP
    completed = Column(Boolean, default=False)
