from database import SessionLocal, User
import hashlib

def hash_password(password):
    """Hash password for security"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_user(username, email, password):
    """Create a new user account"""
    db = SessionLocal()
    
    # Check if user already exists
    existing_user = db.query(User).filter(User.username == username).first()
    if existing_user:
        return {"error": "Username already exists"}
    
    existing_email = db.query(User).filter(User.email == email).first()
    if existing_email:
        return {"error": "Email already exists"}
    
    # Create new user
    hashed_password = hash_password(password)
    new_user = User(username=username, email=email, password=hashed_password)
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    db.close()
    return {"status": "success", "user_id": new_user.id, "username": new_user.username}

def verify_user(username, password):
    """Verify user login credentials"""
    db = SessionLocal()
    
    user = db.query(User).filter(User.username == username).first()
    
    if not user:
        db.close()
        return {"error": "User not found"}
    
    hashed_password = hash_password(password)
    if user.password != hashed_password:
        db.close()
        return {"error": "Incorrect password"}
    
    db.close()
    return {"status": "success", "user_id": user.id, "username": user.username}

def get_user_ratings(user_id):
    """Get all ratings by a user"""
    db = SessionLocal()
    
    from database import UserMealRating
    ratings = db.query(UserMealRating).filter(UserMealRating.user_id == user_id).all()
    
    db.close()
    
    return [{"meal_id": r.meal_id, "rating": r.rating} for r in ratings]
