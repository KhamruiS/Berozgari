from database import SessionLocal, engine, Base
from models import Company, Experiences

Base.metadata.create_all(bind=engine)
db = SessionLocal()

# Safety check: don't seed twice
if db.query(Company).count() > 0:
    print("Database already has companies. Delete placement.db and restart the server first.")
    db.close()
    raise SystemExit

companies = [
    Company(name="Cognizant", role="Programmer Analyst Trainee", package="4 LPA (sample)", eligibility="60% throughout, no active backlogs (sample)"),
    Company(name="Infosys", role="Systems Engineer", package="3.6 LPA (sample)", eligibility="60% throughout, no active backlogs (sample)"),
    Company(name="Wipro", role="Project Engineer", package="3.5 LPA (sample)", eligibility="60% throughout, no active backlogs (sample)"),
    Company(name="TCS", role="Assistant System Engineer", package="3.4 LPA (sample)", eligibility="60% throughout, no active backlogs (sample)"),
    Company(name="Accenture", role="Associate Software Engineer", package="4.5 LPA (sample)", eligibility="60% throughout, no active backlogs (sample)"),
]
db.add_all(companies)
db.commit()

experiences = [
    Experiences(
        company_id=companies[0].id,
        role="Programmer Analyst Trainee",
        year=2025,
        round_type="Aptitude",
        questions="Sample: quantitative aptitude, logical reasoning and basic verbal questions, timed.",
        tips="Sample: practise time management; don't spend too long on one question.",
        status="Approved",
    ),
    Experiences(
        company_id=companies[0].id,
        role="Programmer Analyst Trainee",
        year=2025,
        round_type="Technical",
        questions="Sample: OOP basics, SQL queries, one simple coding problem, and questions on your final-year project.",
        tips="Sample: know every line of your own project and revise DBMS basics.",
        status="Approved",
    ),
    Experiences(
        company_id=companies[1].id,
        role="Systems Engineer",
        year=2025,
        round_type="HR",
        questions="Sample: introduce yourself, strengths and weaknesses, willingness to relocate.",
        tips="Sample: stay calm, keep answers short and honest.",
        status="Approved",
    ),
    Experiences(
        company_id=companies[2].id,
        role="Project Engineer",
        year=2024,
        round_type="Technical",
        questions="Sample: C and Python basics, data structures, and a short coding question.",
        tips="Sample: revise arrays, strings and basic sorting.",
        status="Pending",
    ),
]
db.add_all(experiences)
db.commit()

db.close()
print("Seeded!")