"""Seed synthetic data and test both admin roles with build-only credentials."""
import secrets
import pandas as pd
from app.config import settings
from app.db.database import SessionLocal
from app.db.models import User
from app.db.seed import run_seed
from app.security import hash_password
from fastapi.testclient import TestClient
from app.main import app

def main():
    passwords = {name: secrets.token_urlsafe(32) for name in ("garallah", "ali")}
    run_seed(students_limit=len(pd.read_csv(settings.DATASET_PATH)))
    with SessionLocal() as db:
        first = db.query(User).filter_by(username=settings.DEFAULT_ADMIN_USERNAME).one()
        first.username = "garallah"
        first.password_hash = hash_password(passwords["garallah"])
        db.add(User(username="ali", email="ali@ews.local", full_name="علي", role="admin",
                    is_active=True, password_hash=hash_password(passwords["ali"])))
        db.commit()
    with TestClient(app) as client:
        for name, password in passwords.items():
            res = client.post("/api/auth/login", json={"identifier":name,"password":password})
            assert res.status_code == 200 and res.json()["user"]["role"] == "admin", res.status_code
if __name__ == "__main__":
    main()
