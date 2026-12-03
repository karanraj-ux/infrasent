from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.entities import Officer, User, Department, Complaint
from app.schemas.schemas import OfficerResponse, OfficerCreate
from app.routers.auth import get_current_user

router = APIRouter(prefix="/officers", tags=["Officers"])

@router.get("", response_model=List[OfficerResponse])
def get_officers(department_id: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(Officer)
    if department_id:
        query = query.filter(Officer.department_id == department_id)
    return query.all()

@router.get("/me", response_model=OfficerResponse)
def get_my_officer_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user or current_user.role != "officer":
        raise HTTPException(status_code=403, detail="Current user is not registered as an officer")
    officer = db.query(Officer).filter(Officer.user_id == current_user.id).first()
    if not officer:
        raise HTTPException(status_code=404, detail="Officer profile not found")
    return officer

@router.get("/{officer_id}", response_model=OfficerResponse)
def get_officer(officer_id: int, db: Session = Depends(get_db)):
    officer = db.query(Officer).filter(Officer.id == officer_id).first()
    if not officer:
        raise HTTPException(status_code=404, detail="Officer not found")
    return officer

@router.post("", response_model=OfficerResponse)
def create_officer(officer_in: OfficerCreate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == officer_in.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    dept = db.query(Department).filter(Department.id == officer_in.department_id).first()
    if not dept:
        raise HTTPException(status_code=404, detail="Department not found")
    
    officer = Officer(**officer_in.dict())
    db.add(officer)
    db.commit()
    db.refresh(officer)
    return officer
