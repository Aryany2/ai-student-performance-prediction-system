import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
import joblib
import os

# Create synthetic dataset
np.random.seed(42)
n_samples = 1000

data = {
    'age': np.random.randint(18, 25, n_samples),
    'gender': np.random.choice(['Male', 'Female', 'Other'], n_samples),
    'attendance_percentage': np.random.uniform(50, 100, n_samples),
    'study_hours_per_day': np.random.uniform(1, 10, n_samples),
    'previous_semester_marks': np.random.uniform(40, 100, n_samples),
    'assignment_score': np.random.uniform(0, 100, n_samples),
    'quiz_score': np.random.uniform(0, 100, n_samples),
    'midterm_marks': np.random.uniform(0, 100, n_samples),
    'final_exam_marks': np.random.uniform(0, 100, n_samples),
    'participation_score': np.random.uniform(0, 100, n_samples),
    'internet_access': np.random.choice([True, False], n_samples, p=[0.8, 0.2]),
    'parental_education': np.random.choice(['High School', 'Bachelor', 'Master', 'PhD'], n_samples),
    'family_income': np.random.choice(['Low', 'Medium', 'High'], n_samples),
    'sleep_hours': np.random.uniform(4, 10, n_samples),
    'extra_curricular_activities': np.random.choice([True, False], n_samples)
}

df = pd.DataFrame(data)

# Derive performance category based on a weighted sum to make it realistic
def calculate_performance(row):
    score = (
        row['attendance_percentage'] * 0.2 +
        row['study_hours_per_day'] * 2 +
        row['previous_semester_marks'] * 0.2 +
        row['assignment_score'] * 0.1 +
        row['quiz_score'] * 0.1 +
        row['midterm_marks'] * 0.2 +
        row['final_exam_marks'] * 0.2
    )
    if score > 85:
        return 'Excellent'
    elif score > 65:
        return 'Average'
    elif score > 50:
        return 'Pass'
    else:
        return 'Fail'

df['performance_category'] = df.apply(calculate_performance, axis=1)
df.to_csv('student_data.csv', index=False)
print("Synthetic dataset created: student_data.csv")

# Preprocessing
X = df.drop('performance_category', axis=1)
y = df['performance_category']

# Label Encoding for categorical variables
label_encoders = {}
categorical_cols = ['gender', 'internet_access', 'parental_education', 'family_income', 'extra_curricular_activities']

for col in categorical_cols:
    le = LabelEncoder()
    X[col] = le.fit_transform(X[col])
    label_encoders[col] = le

# Feature Scaling
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Train/Test Split
X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)

# Models
models = {
    'Random Forest': RandomForestClassifier(random_state=42),
    'Decision Tree': DecisionTreeClassifier(random_state=42),
    'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42)
}

best_model = None
best_accuracy = 0
best_model_name = ""

for name, model in models.items():
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"{name} Accuracy: {accuracy:.4f}")
    if accuracy > best_accuracy:
        best_accuracy = accuracy
        best_model = model
        best_model_name = name

print(f"Best Model: {best_model_name} with Accuracy {best_accuracy:.4f}")

# Save the best model, scaler, and label encoders
os.makedirs('../server/models', exist_ok=True)
joblib.dump(best_model, '../server/models/best_model.joblib')
joblib.dump(scaler, '../server/models/scaler.joblib')
joblib.dump(label_encoders, '../server/models/label_encoders.joblib')

# Save feature names for explainability
joblib.dump(X.columns.tolist(), '../server/models/feature_names.joblib')

print("Models saved successfully in ../server/models/")
