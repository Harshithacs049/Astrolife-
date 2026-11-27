# ==============================================================================
# ASTRO HEALTH - SEED DEMONSTRATION DATA
# Seeds sample astronaut profile, 14-day telemetry logs, and routine tasks
# ==============================================================================

import datetime
from database import SessionLocal, engine, Base
from models import Astronaut, HealthMetric, RadiationLog, RoutineTask

def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # Check if astronaut already exists
        astronaut = db.query(Astronaut).first()
        if not astronaut:
            astronaut = Astronaut(
                astronaut_id="ASTRO-7702-EXP8",
                call_sign="Ares Commander",
                full_name="Dr. Alexander Cole",
                email="alexander.cole@astrolife.space",
                age=38,
                mission_name="Artemis VII - Mars Transit Mission",
                mission_duration="Day 42 of 180 Days",
                mission_location="Mars Transit Vehicle (MTV-1)",
                blood_group="O Positive (Rh+)",
                baseline_hr=62,
                baseline_bp_sys=118,
                baseline_bp_dia=76,
                baseline_spo2=99.0,
                baseline_bmd_tscore=0.1,
                medical_history="No known drug allergies. Mild space motion sickness on Sol 1 resolved with hydration."
            )
            db.add(astronaut)
            db.commit()
            db.refresh(astronaut)

            # Seed 14 Days of Telemetry History
            base_date = datetime.datetime.utcnow() - datetime.timedelta(days=14)
            for i in range(14):
                log_date = base_date + datetime.timedelta(days=i)
                sol = 29 + i
                metric = HealthMetric(
                    astronaut_id=astronaut.id,
                    timestamp=log_date,
                    sol=sol,
                    heart_rate=62 + (i % 5),
                    bp_systolic=118 + (i % 6),
                    bp_diastolic=76 + (i % 4),
                    hrv_rmssd=50.0 + (i % 8),
                    spo2=98.5 + (0.1 * (i % 5)),
                    body_temp=36.6 + (0.05 * (i % 4)),
                    blood_glucose=90.0 + (i % 6),
                    status="NOMINAL",
                    context="Morning Resting Baseline"
                )
                db.add(metric)

                # Seed Radiation Log
                rad = RadiationLog(
                    astronaut_id=astronaut.id,
                    timestamp=log_date,
                    daily_dose_msv=0.60 + (0.02 * (i % 5)),
                    cumulative_dose_msv=35.0 + (0.64 * i),
                    solar_particle_alert="NORMAL"
                )
                db.add(rad)

            # Seed Daily Routine Tasks
            tasks = [
                ("06:00 UTC", "Morning Resting Vitals & Saliva Cortisol Check", "VITALS"),
                ("07:30 UTC", "Hydration Bolus (500 mL) & High-Protein Breakfast", "HYDRATION"),
                ("09:00 UTC", "ARED Resistance Training: Squat & Deadlift (60m)", "EXERCISE"),
                ("11:30 UTC", "Active Radiation Dosimeter (CANS) Synchronize", "VITALS"),
                ("13:00 UTC", "Midday Calorie Intake & Micronutrient Check", "NUTRITION"),
                ("14:30 UTC", "T2 Treadmill Aerobic Ground Reaction Protocol (45m)", "EXERCISE"),
                ("16:30 UTC", "SANS Visual Acuity & Ophthalmic Amsler Check", "SELF_EXAM"),
                ("19:00 UTC", "Dinner & Electrolyte Re-equilibration Check", "NUTRITION"),
                ("21:00 UTC", "Circadian Light Dimming & Sleep Hygiene Prep", "SLEEP")
            ]

            for time_utc, title, cat in tasks:
                t = RoutineTask(
                    title=title,
                    time_utc=time_utc,
                    category=cat,
                    completed=(cat in ["VITALS", "HYDRATION", "EXERCISE"])
                )
                db.add(t)

            db.commit()
            print("✓ Database seeded successfully with sample astronaut, telemetry, and routine tasks.")
        else:
            print("✓ Database already seeded.")
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
