"""Seed demo users into USER_HASH (idempotent). Usage: python seed.py"""
from flask_app_login import db, create_user

DEMO_USERS = {"demo": "Demo1234!", "alice": "Alice1234!", "bob": "Bob1234!"}

with db() as con:
    for u, p in DEMO_USERS.items():
        print(f"{u}: {'created' if create_user(con, u, p) else 'already exists'}")
