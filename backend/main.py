# ==============================================================================
# ASTRO HEALTH - FASTAPI BACKEND SERVER
# REST APIs for Telemetry, Astronaut Profile, Clinical Assessment & AstroAI
# NASA Space Apps Challenge
# ==============================================================================

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
import datetime
from sqlalchemy.orm import Session

from database import engine, get_db, Base
from models import Astronaut, HealthMetric, RadiationLog, SelfExamRecord, RoutineTask
from seed_data import seed_database

# Create tables and seed data
Base.metadata.create_all(bind=engine)
seed_database()

app = FastAPI(
    title="ASTRO HEALTH API",
    description="Intelligent Astronaut Health Monitoring and Autonomous Decision-Support Backend API for Long-Duration Space Missions.",
    version="2.0.0"
)

# Enable CORS for frontend clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------------------------------------------------------------------
# PYDANTIC SCHEMAS
# ------------------------------------------------------------------------------

class VitalInput(BaseModel):
    heart_rate: int = Field(..., ge=30, le=240)
    bp_systolic: int = Field(..., ge=60, le=260)
    bp_diastolic: int = Field(..., ge=40, le=160)
    hrv_rmssd: Optional[float] = 52.0
    spo2: Optional[float] = 98.5
    body_temp: Optional[float] = 36.7
    blood_glucose: Optional[float] = 92.0
    context: Optional[str] = "Manual Entry"

class SelfExamInput(BaseModel):
    exam_type: str
    findings: str
    severity: Optional[str] = "NORMAL"
    notes: Optional[str] = None

class AIChatQuery(BaseModel):
    message: str

# ------------------------------------------------------------------------------
# API ROUTES
# ------------------------------------------------------------------------------

@app.get("/")
def root():
    return {
        "system": "ASTRO HEALTH Autonomous Telemetry Server",
        "status": "ONLINE",
        "architecture": "NASA Human Research Program (HRP) Compliant",
        "api_docs": "/docs"
    }

@app.get("/api/v1/status")
def system_status():
    return {
        "status": "NOMINAL",
        "mission": "Artemis VII - Mars Transit",
        "mission_clock": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "telemetry_stream": "ACTIVE",
        "cdss_engine": "ACTIVE"
    }

# 1. Astronaut Profile
@app.get("/api/v1/astronaut/profile")
def get_astronaut_profile(db: Session = Depends(get_db)):
    astro = db.query(Astronaut).first()
    if not astro:
        raise HTTPException(status_code=404, detail="Astronaut profile not found")
    return {
        "astronaut_id": astro.astronaut_id,
        "call_sign": astro.call_sign,
        "full_name": astro.full_name,
        "age": astro.age,
        "email": astro.email,
        "mission_name": astro.mission_name,
        "mission_duration": astro.mission_duration,
        "mission_location": astro.mission_location,
        "blood_group": astro.blood_group,
        "baseline_measurements": {
            "resting_hr": astro.baseline_hr,
            "blood_pressure": f"{astro.baseline_bp_sys}/{astro.baseline_bp_dia} mmHg",
            "spo2": astro.baseline_spo2,
            "bmd_tscore": astro.baseline_bmd_tscore
        },
        "medical_history": astro.medical_history
    }

# 2. Health Vitals & Telemetry
@app.get("/api/v1/health/vitals")
def get_recent_vitals(db: Session = Depends(get_db)):
    records = db.query(HealthMetric).order_by(HealthMetric.timestamp.desc()).limit(15).all()
    return [
        {
            "id": r.id,
            "timestamp": r.timestamp.isoformat(),
            "sol": r.sol,
            "heart_rate": r.heart_rate,
            "bp": f"{r.bp_systolic}/{r.bp_diastolic}",
            "hrv": r.hrv_rmssd,
            "spo2": r.spo2,
            "body_temp": r.body_temp,
            "blood_glucose": r.blood_glucose,
            "status": r.status,
            "context": r.context
        }
        for r in records
    ]

@app.post("/api/v1/health/vitals")
def log_vital_reading(vital: VitalInput, db: Session = Depends(get_db)):
    astro = db.query(Astronaut).first()
    
    # Intelligent Health Assessment Logic (NASA Criteria)
    status_label = "NOMINAL"
    if vital.heart_rate > 100 or vital.bp_systolic > 140 or (vital.spo2 and vital.spo2 < 93.0):
        status_label = "CRITICAL"
    elif vital.heart_rate > 85 or vital.bp_systolic > 130 or (vital.spo2 and vital.spo2 < 95.0):
        status_label = "CAUTION"

    metric = HealthMetric(
        astronaut_id=astro.id if astro else 1,
        timestamp=datetime.datetime.utcnow(),
        sol=42,
        heart_rate=vital.heart_rate,
        bp_systolic=vital.bp_systolic,
        bp_diastolic=vital.bp_diastolic,
        hrv_rmssd=vital.hrv_rmssd,
        spo2=vital.spo2,
        body_temp=vital.body_temp,
        blood_glucose=vital.blood_glucose,
        status=status_label,
        context=vital.context
    )
    db.add(metric)
    db.commit()
    db.refresh(metric)

    return {
        "success": True,
        "message": "Telemetry reading logged and processed by clinical assessment engine.",
        "assigned_status": status_label,
        "reading_id": metric.id
    }

# 3. Radiation Dosimetry
@app.get("/api/v1/radiation/summary")
def get_radiation_summary(db: Session = Depends(get_db)):
    latest_rad = db.query(RadiationLog).order_by(RadiationLog.timestamp.desc()).first()
    return {
        "current_dose_rate_msv_per_day": latest_rad.daily_dose_msv if latest_rad else 0.64,
        "cumulative_mission_dose_msv": latest_rad.cumulative_dose_msv if latest_rad else 42.8,
        "nasa_career_limit_msv": 600.0,
        "career_limit_percentage": round(((latest_rad.cumulative_dose_msv if latest_rad else 42.8) / 600.0) * 100, 2),
        "solar_particle_alert": latest_rad.solar_particle_alert if latest_rad else "NORMAL",
        "cans_instrument_status": "ONLINE - SYNCHRONIZED"
    }

# 4. Medical Self-Examination
@app.post("/api/v1/self-exam")
def submit_self_exam(exam: SelfExamInput, db: Session = Depends(get_db)):
    astro = db.query(Astronaut).first()
    record = SelfExamRecord(
        astronaut_id=astro.id if astro else 1,
        timestamp=datetime.datetime.utcnow(),
        exam_type=exam.exam_type,
        findings=exam.findings,
        severity=exam.severity,
        notes=exam.notes
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "success": True,
        "message": f"Autonomous self-exam ({exam.exam_type}) recorded. Staged for Flight Surgeon telemetry pass.",
        "record_id": record.id
    }

# 5. AI Health Assistant
@app.post("/api/v1/ai/chat")
def chat_with_astro_ai(query: AIChatQuery):
    q = query.message.lower()
    
    # NASA HRP Knowledge Base Response Logic
    if "radiation" in q or "dose" in q or "spe" in q:
        response = (
            "According to NASA Radiation Health standards, nominal deep-space GCR dose rates range from 0.6 to 0.8 mSv/day. "
            "If an active Solar Particle Event (SPE) is triggered, dose rates can spike rapidly. Astronauts should immediately retreat to the "
            "polyethylene/water-shielded habitat storm shelter."
        )
    elif "sans" in q or "eye" in q or "vision" in q or "blur" in q:
        response = (
            "Spaceflight-Associated Neuro-ocular Syndrome (SANS) is caused by microgravity cephalad fluid redistribution elevating optic nerve sheath diameter (ONSD). "
            "It can cause posterior globe flattening and hyperopic shifts. We recommend testing your near acuity using the SANS self-exam tool and scheduling an OCT ultrasound."
        )
    elif "heart" in q or "bp" in q or "hr" in q or "tachycardia" in q:
        response = (
            "Microgravity fluid shift triggers acute diuresis and a 10–15% reduction in total circulating blood volume. "
            "Elevated resting HR (>85 BPM) can indicate dehydration or ambient CO2 elevation (>3.0 mmHg). Please rest quietly for 10 minutes, consume 500 mL of electrolyte fluid, and verify cabin ppCO2."
        )
    elif "bone" in q or "muscle" in q or "ared" in q:
        response = (
            "In zero gravity, weight-bearing bones lose 1.0–1.5% mineral density per month due to osteoclast uncoupling. "
            "To prevent severe osteoporosis and muscle extensor atrophy, complete your daily 2.5 hours of conditioning: heavy ARED axial loading (squats, deadlifts) and T2 impact running."
        )
    else:
        response = (
            "Query received. Based on NASA Human Research Program (HRP) spaceflight medicine protocols, please maintain your daily vital checks and scheduled countermeasure exercises. "
            "Remember that AstroAI provides educational guidance and does not replace flight surgeon clinical evaluation."
        )

    return {
        "query": query.message,
        "ai_response": response,
        "safety_disclaimer": "AstroAI decision-support system. Not a substitute for Flight Surgeon clinical diagnosis."
    }

# 6. Daily Routine Schedule
@app.get("/api/v1/routine/tasks")
def get_daily_routine(db: Session = Depends(get_db)):
    tasks = db.query(RoutineTask).all()
    return [
        {
            "id": t.id,
            "title": t.title,
            "time_utc": t.time_utc,
            "category": t.category,
            "completed": t.completed
        }
        for t in tasks
    ]
