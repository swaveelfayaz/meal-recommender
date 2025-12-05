import pandas as pd

def load_meals():
    """Load meals dataset from CSV"""
    df = pd.read_csv('meals.csv')
    return df
