import os
import datetime
from app.core.database import SessionLocal, engine, Base
from app.core.security import get_password_hash
from app.models.entities import (
    User,
    Department,
    Officer
)
from app.scripts.ingest_real_data import clean_and_ingest_real_data

def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Clear existing data if needed or check if already seeded
    admin_exists = db.query(User).filter(User.email == "admin@civicai.gov").first()
    if not admin_exists:
        print("Seeding CivicAI departments, officers, and user accounts...")

        # 1. Departments
        departments_data = [
            {"name": "Roads & Infrastructure", "code": "ROADS", "description": "Maintenance of highways, local roads, bridges, and pavements.", "contact_email": "roads@civicai.gov", "contact_phone": "+1-800-ROADS-01"},
            {"name": "Waste & Sanitation", "code": "SANITATION", "description": "Municipal waste collection, recycling, and illegal dumping cleanups.", "contact_email": "waste@civicai.gov", "contact_phone": "+1-800-WASTE-02"},
            {"name": "Water Supply & Sewerage", "code": "WATER", "description": "Drinking water networks, sewer mains, and storm drain operations.", "contact_email": "water@civicai.gov", "contact_phone": "+1-800-WATER-03"},
            {"name": "Electricity & Public Lighting", "code": "POWER", "description": "Street lighting poles, traffic junction power, and public electrical safety.", "contact_email": "power@civicai.gov", "contact_phone": "+1-800-POWER-04"},
            {"name": "Traffic & Transit Management", "code": "TRAFFIC", "description": "Traffic signals, signage, lane markings, and pedestrian crossings.", "contact_email": "traffic@civicai.gov", "contact_phone": "+1-800-TRAFF-05"},
            {"name": "Urban Forestry & Horticulture", "code": "HORTICULTURE", "description": "Park trees, dangerous roadside overhangs, and storm tree clearances.", "contact_email": "parks@civicai.gov", "contact_phone": "+1-800-PARKS-06"},
            {"name": "Animal Welfare & Public Health", "code": "ANIMAL_WELFARE", "description": "Stray animal rescue, rabies vaccinations, and public health checks.", "contact_email": "animals@civicai.gov", "contact_phone": "+1-800-ANIMA-07"},
            {"name": "Disaster & Flood Response", "code": "DISASTER_MGMT", "description": "Flash flooding, monsoonal waterlogging, and emergency evacuations.", "contact_email": "disaster@civicai.gov", "contact_phone": "+1-800-FLOOD-08"},
        ]

        dept_objs = {}
        for d_data in departments_data:
            dept = Department(**d_data)
            db.add(dept)
            db.flush()
            dept_objs[dept.code] = dept

        # 2. Users
        admin_user = User(
            email="admin@civicai.gov",
            hashed_password=get_password_hash("admin123"),
            full_name="Chief Administrator Sarah Sterling",
            role="admin",
            phone="+1-555-0100"
        )
        db.add(admin_user)

        citizen_1 = User(
            email="citizen.alex@civicai.org",
            hashed_password=get_password_hash("citizen123"),
            full_name="Alex Rivera",
            role="citizen",
            phone="+1-555-0101",
            civic_credits=240
        )
        citizen_2 = User(
            email="citizen.priya@civicai.org",
            hashed_password=get_password_hash("citizen123"),
            full_name="Priya Sharma",
            role="citizen",
            phone="+1-555-0102",
            civic_credits=310
        )
        citizen_3 = User(
            email="citizen.marcus@civicai.org",
            hashed_password=get_password_hash("citizen123"),
            full_name="Marcus Vance",
            role="citizen",
            phone="+1-555-0103",
            civic_credits=180
        )
        citizen_4 = User(
            email="citizen.ananya@civicai.org",
            hashed_password=get_password_hash("citizen123"),
            full_name="Ananya Desai",
            role="citizen",
            phone="+1-555-0104",
            civic_credits=420
        )
        db.add_all([citizen_1, citizen_2, citizen_3, citizen_4])
        db.flush()

        # Officers
        officers_data = [
            ("officer.chen@civicai.gov", "Inspector David Chen", "ROADS", "RD-4402", "Senior Pavement Inspector", "Zone North Sector 4"),
            ("officer.patel@civicai.gov", "Superintendent Rajesh Patel", "SANITATION", "SN-1092", "Zonal Sanitation Chief", "Zone Central"),
            ("officer.rodriguez@civicai.gov", "Lead Engineer Elena Rodriguez", "WATER", "WT-8831", "Hydraulic Network Lead", "Zone South & East"),
            ("officer.kwame@civicai.gov", "Senior Lineman Samuel Kwame", "POWER", "PW-3021", "Public Lighting Superintendent", "City Grid District 1"),
            ("officer.zhao@civicai.gov", "Captain Wei Zhao", "TRAFFIC", "TR-7719", "Transit Signal Specialist", "Metro Arterials"),
            ("officer.singh@civicai.gov", "Arborist Vikram Singh", "HORTICULTURE", "PK-5510", "Urban Arborist In-Charge", "Parks & Greenways"),
        ]

        for email, name, dept_code, badge, desig, zone in officers_data:
            user = User(
                email=email,
                hashed_password=get_password_hash("officer123"),
                full_name=name,
                role="officer",
                phone="+1-555-0150"
            )
            db.add(user)
            db.flush()

            off = Officer(
                user_id=user.id,
                department_id=dept_objs[dept_code].id,
                badge_number=badge,
                designation=desig,
                assigned_zone=zone,
                status="available",
                resolved_count=18,
                avg_resolution_time_hrs=14.5,
                performance_credits=450
            )
            db.add(off)
            db.flush()

        db.commit()

    db.close()

    # Now ingest 100% authentic municipal grievance data from government portal
    clean_and_ingest_real_data()

if __name__ == "__main__":
    seed_database()
