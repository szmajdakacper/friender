import sys
import os

# Ensure the backend directory is on the Python path
sys.path.insert(0, os.path.dirname(__file__))

from app.database import engine, SessionLocal, Base
from app.models import User, Interest, Swipe, Match, Message  # noqa: F401 — register models
from app.seed import seed_interests, seed_users


def main():
    # Create all tables
    Base.metadata.create_all(bind=engine)

    # Seed interests
    db = SessionLocal()
    try:
        seed_interests(db)
        seed_users(db)
    finally:
        db.close()

    # Run server
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    main()
