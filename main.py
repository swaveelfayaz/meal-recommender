import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from recommender import recommend_meals, rate_meal
from auth import create_user, verify_user, get_user_ratings
from database import SessionLocal, UserMealRating

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/ping")
def ping():
    return {"message": "Hello from Meal Recommender!"}

@app.post("/signup")
def signup(signup_data: dict):
    """Create a new user account"""
    username = signup_data.get("username")
    email = signup_data.get("email")
    password = signup_data.get("password")
    
    if not username or not email or not password:
        return {"error": "Username, email, and password required"}
    
    result = create_user(username, email, password)
    return result

@app.post("/login")
def login(login_data: dict):
    """Login user"""
    username = login_data.get("username")
    password = login_data.get("password")
    
    if not username or not password:
        return {"error": "Username and password required"}
    
    result = verify_user(username, password)
    return result

@app.post("/recommend")
def get_recommendations(user_input: dict):
    """Get meal recommendations based on user input"""
    results = recommend_meals(user_input)
    return {"recommendations": results, "count": len(results)}

@app.post("/rate")
def rate_meal_endpoint(rating_data: dict):
    """Accept user rating for a meal"""
    user_id = rating_data.get("user_id")
    meal_id = rating_data.get("meal_id")
    rating = rating_data.get("rating")
    
    if not meal_id or not rating:
        return {"error": "meal_id and rating required"}
    
    # Store in database if user_id is valid
    if user_id and user_id != "guest":
        db = SessionLocal()
        new_rating = UserMealRating(user_id=user_id, meal_id=meal_id, rating=rating)
        db.add(new_rating)
        db.commit()
        db.close()
    
    result = rate_meal(user_id, meal_id, rating)
    return result

@app.get("/user/{user_id}/ratings")
def get_user_rating_history(user_id: int):
    """Get all ratings by a user"""
    ratings = get_user_ratings(user_id)
    return {"user_id": user_id, "ratings": ratings}
