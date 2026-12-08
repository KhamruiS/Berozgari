from database import SessionLocal
from models import Users

db = SessionLocal()
u = db.query(Users).filter(Users.email == "khamruisubhayan@gmail.com").first()
if u:
    u.is_admin = True
    db.commit()
    print("Done")
else:
    print("User not found")
db.close()