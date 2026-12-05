import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from getpass import getpass
from sqlalchemy import select
from app.database import initialize, Session
from app.models import User
from app.auth import hasher

def main():
    username=input("Admin username: ").strip().lower()
    password=getpass("Password (12+ characters): ")
    if not 1<=len(username)<=80 or not 12<=len(password)<=256:
        raise SystemExit("Invalid username or password length")
    if password != getpass("Confirm password: "):
        raise SystemExit("Passwords do not match")
    initialize()
    with Session() as db:
        if db.scalar(select(User).where(User.username==username)):
            raise SystemExit("Username already exists")
        db.add(User(username=username,password_hash=hasher.hash(password),role="admin"))
        db.commit()
    print("Administrator created.")

if __name__=="__main__":
    main()
