import pandas as pd
from sklearn.ensemble import RandomForestRegressor
import joblib

# Example: Training with "Simulation Data"
# Features: [DayOfWeek, Hour, ServiceTypeID, CurrentQueueLength]
def train_forecaster():
    # In a real project, this data comes from your HistoricalData table
    data = {
        'day': [0, 0, 1, 1, 2, 2, 3, 3], 
        'hour': [9, 14, 9, 14, 10, 15, 9, 16],
        'queue_len': [2, 15, 1, 10, 5, 20, 3, 12],
        'wait_time': [10, 60, 5, 45, 20, 80, 12, 50]
    }
    df = pd.DataFrame(data)
    X = df[['day', 'hour', 'queue_len']]
    y = df['wait_time']
    
    model = RandomForestRegressor(n_estimators=100)
    model.fit(X, y)
    joblib.dump(model, 'peak_forecaster.pkl')

def get_forecast(day, hour, current_len):
    model = joblib.load('peak_forecaster.pkl')
    prediction = model.predict([[day, hour, current_len]])
    return round(prediction[0], 1)