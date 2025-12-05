import pandas as pd
from data_loader import load_meals
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

def get_daily_calories(age, weight, height, goal):
    """Calculate daily calorie target using Mifflin-St Jeor formula"""
    bmr = 10 * weight + 6.25 * height - 5 * age + 5
    
    if goal == "lose":
        return int(bmr * 1.4 - 500)
    elif goal == "gain":
        return int(bmr * 1.4 + 500)
    else:
        return int(bmr * 1.4)

def content_based_score(meals, target_calories, target_protein_ratio=0.3):
    """Score meals based on nutritional similarity to target"""
    scores = []
    
    for idx, meal in meals.iterrows():
        # Calorie similarity (closer to target = higher score)
        cal_diff = abs(meal['calories'] - target_calories)
        cal_score = max(0, 100 - (cal_diff / target_calories * 100))
        
        # Protein ratio (good for muscle building)
        total_macros = meal['protein'] + meal['carbs'] + meal['fat']
        if total_macros > 0:
            protein_ratio = meal['protein'] / total_macros
        else:
            protein_ratio = 0
        
        protein_score = abs(protein_ratio - target_protein_ratio) * 100
        
        # Combine scores
        combined_score = (cal_score * 0.7) + (protein_score * 0.3)
        scores.append(combined_score)
    
    return np.array(scores)

def collaborative_filtering_score(meals, user_history=[]):
    """Score meals based on user ratings and popularity"""
    
    # If user has rated meals before, find similar users
    if not user_history:
        # New user: use meal popularity (avg_rating)
        scores = meals['avg_rating'].values * 10  # Scale up for visibility
        return scores
    
    # Existing user: find similar meals to their rated meals
    # For now, use simple approach: highly rated meals + diversity
    scores = (meals['avg_rating'].values * 5) + np.random.rand(len(meals)) * 2
    return scores

def recommend_meals(user_input):
    """Recommend meals using hybrid approach (content-based + collaborative)"""
    
    age = user_input.get("age", 25)
    weight = user_input.get("weight", 70)
    height = user_input.get("height", 170)
    goal = user_input.get("goal", "maintain")
    vegetarian = user_input.get("vegetarian", False)
    dislikes = user_input.get("dislikes", [])
    budget_max = user_input.get("budget_max", 200)
    user_id = user_input.get("user_id", "guest")
    
    meals = load_meals()
    
    daily_calories = get_daily_calories(age, weight, height, goal)
    meal_calories_target = daily_calories // 3
    
    # Filter meals
    filtered = meals.copy()
    
    if vegetarian:
        filtered = filtered[filtered['vegetarian'] == 'yes']
    
    filtered = filtered[filtered['cost'] <= budget_max]
    
    for dislike in dislikes:
        filtered = filtered[~filtered['name'].str.contains(dislike, case=False)]
    
    # Content-based scoring
    content_scores = content_based_score(
        filtered, 
        meal_calories_target,
        target_protein_ratio=0.25 if goal == "gain" else 0.25
    )
    
    # Collaborative filtering scoring
    collab_scores = collaborative_filtering_score(filtered, user_history=[])
    
    # Hybrid: combine both (70% content-based, 30% collaborative)
    filtered_copy = filtered.copy()
    filtered_copy['final_score'] = (content_scores * 0.7) + (collab_scores * 0.3)
    
    # Sort by final score (higher is better)
    filtered_copy = filtered_copy.sort_values('final_score', ascending=False)
    
    # Return top 5
    results = filtered_copy[['meal_id', 'name', 'calories', 'protein', 'carbs', 'fat', 'cuisine', 'cost', 'avg_rating']].head(5)
    
    return results.to_dict('records')

def rate_meal(user_id, meal_id, rating):
    """Store user rating for collaborative filtering"""
    try:
        ratings_df = pd.read_csv('user_ratings.csv')
    except:
        ratings_df = pd.DataFrame(columns=['user_id', 'meal_id', 'rating', 'timestamp'])
    
    # Add new rating
    new_rating = {
        'user_id': user_id,
        'meal_id': meal_id,
        'rating': rating,
        'timestamp': pd.Timestamp.now()
    }
    
    ratings_df = pd.concat([ratings_df, pd.DataFrame([new_rating])], ignore_index=True)
    ratings_df.to_csv('user_ratings.csv', index=False)
    
    # Update meal average rating
    meals_df = pd.read_csv('meals.csv')
    meal_ratings = ratings_df[ratings_df['meal_id'] == meal_id]['rating']
    
    if len(meal_ratings) > 0:
        avg_rating = meal_ratings.mean()
        meals_df.loc[meals_df['meal_id'] == meal_id, 'avg_rating'] = avg_rating
        meals_df.loc[meals_df['meal_id'] == meal_id, 'times_rated'] = len(meal_ratings)
        meals_df.to_csv('meals.csv', index=False)
    
    return {"status": "success", "message": "Rating saved"}
