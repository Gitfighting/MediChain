from sqlalchemy.orm import Session
import models, auth, database

def create_demo_user():
    db = database.SessionLocal()
    try:
        user = db.query(models.User).filter(models.User.username == "demo").first()
        if not user:
            print("Creating demo user...")
            hashed_password = auth.get_password_hash("demo123")
            demo_user = models.User(
                username="demo",
                email="demo@example.com",
                hashed_password=hashed_password
            )
            db.add(demo_user)
            db.commit()
            print("Demo user created (demo/demo123)")
        else:
            print("Demo user already exists")
    except Exception as e:
        print(f"Error creating demo user: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_demo_user()
