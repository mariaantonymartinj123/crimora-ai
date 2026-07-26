from backend.database import SessionLocal
from backend.models.crime import Crime


db = SessionLocal()

try:
    total = db.query(Crime).count()
    print(f"Total crime records: {total}")
finally:
    db.close()