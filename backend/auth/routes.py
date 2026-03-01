import sys
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

sys.path.append(r"/Users/hungcucu/Documents/vsl_web_new/backend/modules")
sys.path.append (r"/Users/hungcucu/Documents/vsl_web_new/backend/monitor")

from modules.database import SessionLocal
from modules.create_table import User
from auth.utils import create_access_token
from modules.schemas import UserCreate, UserLogin, UserResponse
from auth.verify import hash_password, verify_password
from monitor.create_table import ActivityLog, LessonCompletion

from sqlalchemy import func, text
from datetime import datetime, timedelta



router = APIRouter(prefix="", tags=["auth"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

# ==========================================
# 1. USER REGISTRATION
# Flow:
# - Receives UserCreate payload containing username, email, and password.
# - Queries the database to prevent duplicate usernames.
# - Reversibly hashes the given password via hash_password().
# - Instantiates and saves the new User in the PostgreSQL database.
# ==========================================
@router.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    try:
        existing_user = db.query(User).filter(User.username == user.username).first() #auth
        if existing_user:
            raise HTTPException(status_code=400, detail="Username already exists")

        hashed_pw = hash_password(user.password)
        new_user = User(username=user.username, email=user.email, hashed_password=hashed_pw)
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


# ==========================================
# 2. USER LOGIN
# Flow:
# - Validates user identity using email. 
# - First retrieves the User object from the DB query.
# - Uses verify_password() to validate the hashed credential (handles fallback to plain-text for legacy accounts).
# - Synthesizes a JWT access token encoding the email and ID for secure frontend transition.
# - Logs a "login" event asynchronously into ActivityLog to measure platform usage.
# ==========================================
@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    try:
        # Find user by email
        db_user = db.query(User).filter(User.email == user.email).first()
        if not db_user:
            raise HTTPException(status_code=401, detail="Invalid email or password")
        
        # Verify password - try hash verification first, fall back to plain text comparison
        stored_password = db_user.hashed_password
        password_valid = False
        
        try:
            # Try to verify as hash first
            password_valid = verify_password(user.password, stored_password)
        except Exception:
            # If hash verification fails (e.g., password is stored as plain text), do plain text comparison
            password_valid = (user.password == stored_password)
        
        if not password_valid:
            raise HTTPException(status_code=401, detail="Invalid email or password")

        token = create_access_token({"sub": db_user.email, "user_id": db_user.id})
        
        # Log login event
        try:
            login_event = ActivityLog(
                user_id=db_user.id,
                event_type="login",
                detail=f"User logged in from email: {user.email}"
            )
            db.add(login_event)
            db.commit()
        except Exception:
            db.rollback()
            # Don't fail login if logging fails
        
        # Return user data along with token
        return {
            "access_token": token, 
            "token_type": "bearer",
            "user": {
                "id": db_user.id,
                "username": db_user.username,
                "email": db_user.email
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


# ==========================================
# 3. ADMIN AUTHENTICATION
# Flow:
# - Validates an admin against their distinct username and password combination.
# - After identical password hash verification, explicitly checks the `is_admin` boolean flag on the DB record.
# - Without `is_admin = True`, access is denied (403 Forbidden). 
# - Returns a JWT token valid exclusively for admin domains.
# - Logs the admin login into the ActivityLog table.
# ==========================================
@router.post("/admin/login")
def admin_login(payload: dict, db: Session = Depends(get_db)):
    """Authenticate an admin account. Checks users table for is_admin=True.
    Expected payload: { "username": "..." } and "password".
    Supports both hashed and plain text passwords.
    """
    username = payload.get("username")
    password = payload.get("password")
    if not username or not password:
        raise HTTPException(status_code=400, detail="username and password required")

    try:
        # Check users table for admin user
        db_user = db.query(User).filter(User.username == username).first()
        if not db_user:
            raise HTTPException(status_code=401, detail="Invalid admin credentials")
        
        # Verify password - try hash verification first, fall back to plain text comparison
        stored_password = db_user.hashed_password
        password_valid = False
        
        try:
            # Try to verify as hash first
            password_valid = verify_password(password, stored_password)
        except Exception:
            # If hash verification fails (e.g., password is stored as plain text), do plain text comparison
            password_valid = (password == stored_password)
        
        if not password_valid:
            raise HTTPException(status_code=401, detail="Invalid admin credentials")
        
        # Check if user is admin
        if not getattr(db_user, 'is_admin', False):
            raise HTTPException(status_code=403, detail="User does not have admin privileges")

        token = create_access_token({"sub": db_user.username})
        
        # Log admin login event
        try:
            login_event = ActivityLog(
                user_id=db_user.id,
                event_type="login",
                detail=f"Admin logged in: {username}"
            )
            db.add(login_event)
            db.commit()
        except Exception:
            db.rollback()
            # Don't fail login if logging fails
        
        return {"access_token": token, "token_type": "bearer"}
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Rollback on any other database errors
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


# Lesson logging
# ==========================================
# 4. SYSTEM LOGGING & MONITORING 
# Flow:
# - Generic route accepting system trace occurrences (event types like 'view_lesson', 'complete_lesson').
# - Logs the transaction directly into ActivityLog.
# - If the event is strictly "complete_lesson", writes a LessonCompletion threshold explicitly.
# ==========================================
@router.post("/log")
def log_event(event: dict, db: Session = Depends(get_db)):
    # expected event: { "user_id": 1, "event_type": "view_lesson", "detail": "...", "lesson_id": 2 }
    new = ActivityLog(user_id=event.get("user_id"), event_type=event["event_type"], detail=event.get("detail"))
    db.add(new)
    if event.get("event_type") == "complete_lesson" and event.get("lesson_id"):
        comp = LessonCompletion(lesson_id=event["lesson_id"], user_id=event.get("user_id"), progress=100.0)
        db.add(comp)
    db.commit()
    return {"status":"ok"}



@router.get("/debug-db")
def debug_db(db: Session = Depends(get_db)):
    dbname = db.execute(text("SELECT current_database()")).scalar()
    user = db.execute(text("SELECT current_user")).scalar()
    schema = db.execute(text("SELECT current_schema()")).scalar()
    return {"current_database": dbname, "current_user": user, "current_schema": schema}        