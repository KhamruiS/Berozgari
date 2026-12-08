from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from database import engine, get_db, Base
from models import Company, Experiences, Users
import bcrypt
import jwt
from datetime import datetime, timedelta, timezone

SECRET_KEY = "change-this-to-a-long-random-string"
ALGORITHM = "HS256"

Base.metadata.create_all(bind=engine)
app = FastAPI()

# ---------- Admin check (must be defined before the endpoints that use it) ----------

bearer = HTTPBearer()

def get_admin(creds: HTTPAuthorizationCredentials = Depends(bearer), db: Session = Depends(get_db)):
    try:
        data = jwt.decode(creds.credentials, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = db.query(Users).filter(Users.id == int(data["sub"])).first()
    if user is None or not user.is_admin:
        raise HTTPException(status_code=403, detail="Admins only")
    return user

# ---------- Companies ----------

@app.get("/Companies")
def list_companies(db: Session = Depends(get_db)):
    return db.query(Company).all()

@app.post("/Companies")
def add_company(name: str, role: str = "", package: str = "", eligibility: str = "", db: Session = Depends(get_db)):
    c = Company(name=name, role=role, package=package, eligibility=eligibility)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

# ---------- Experiences ----------

@app.post("/Experiences")
def add_experience(company_id: int, role: str, year: int, round_type: str, questions: str, tips: str, db: Session = Depends(get_db)):
    e = Experiences(company_id=company_id, role=role, year=year, round_type=round_type, questions=questions, tips=tips)
    db.add(e)
    db.commit()
    db.refresh(e)
    return e

@app.get("/Experiences")
def list_experiences(company_id: int = None, role: str = None, year: int = None, round_type: str = None, db: Session = Depends(get_db)):
    q = db.query(Experiences).filter(Experiences.status == "Approved")
    if company_id:
        q = q.filter(Experiences.company_id == company_id)
    if role:
        q = q.filter(Experiences.role == role)
    if year:
        q = q.filter(Experiences.year == year)
    if round_type:
        q = q.filter(Experiences.round_type == round_type)
    return q.all()

# ---------- Admin endpoints (now protected) ----------

@app.get("/Admin/Pending")
def list_pending(db: Session = Depends(get_db), admin: Users = Depends(get_admin)):
    return db.query(Experiences).filter(Experiences.status == "Pending").all()

@app.put("/Admin/Approve/{experience_id}")
def approve_experience(experience_id: int, db: Session = Depends(get_db), admin: Users = Depends(get_admin)):
    e = db.query(Experiences).filter(Experiences.id == experience_id).first()
    if e is None:
        raise HTTPException(status_code=404, detail="Experience not found")
    e.status = "Approved"
    db.commit()
    db.refresh(e)
    return e

@app.put("/Admin/Reject/{experience_id}")
def reject_experience(experience_id: int, db: Session = Depends(get_db), admin: Users = Depends(get_admin)):
    e = db.query(Experiences).filter(Experiences.id == experience_id).first()
    if e is None:
        raise HTTPException(status_code=404, detail="Experience not found")
    e.status = "Rejected"
    db.commit()
    db.refresh(e)
    return e

# ---------- Register and login ----------

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

@app.post("/Register")
def register(email: str, password: str, db: Session = Depends(get_db)):
    existing = db.query(Users).filter(Users.email == email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already taken")
    u = Users(email=email, hashed_password=hash_password(password))
    db.add(u)
    db.commit()
    db.refresh(u)
    return {"id": u.id, "email": u.email}

@app.post("/Login")
def login(email: str, password: str, db: Session = Depends(get_db)):
    user = db.query(Users).filter(Users.email == email).first()
    if user is None or not bcrypt.checkpw(password.encode(), user.hashed_password.encode()):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    payload = {
        "sub": str(user.id),
        "exp": datetime.now(timezone.utc) + timedelta(hours=12),
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return {"access_token": token}