import pandas as pd
import pickle
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import warnings

# Ignore warnings for a cleaner terminal output
warnings.filterwarnings('ignore')

print("Loading GTD Dataset for Advanced Model...")
# Load dataset with the 6 specific features + the target attack type
columns_to_keep = ['region_txt', 'targtype1_txt', 'weaptype1_txt', 'suicide', 'nkill', 'nwound', 'attacktype1_txt']
try:
    df = pd.read_csv('data/globalterrorism.csv', encoding='latin1', usecols=columns_to_keep, low_memory=False)
except FileNotFoundError:
    print("Error: data/globalterrorism.csv not found. Please make sure it is in the 'data' folder.")
    exit()

# Clean the data: Fill missing casualty numbers with 0, then drop rows with missing text
df["nkill"] = df["nkill"].fillna(0)
df["nwound"] = df["nwound"].fillna(0)
df.dropna(inplace=True)

print("Encoding features...")
feature_encoders = {}
categorical_features = ['region_txt', 'targtype1_txt', 'weaptype1_txt']

# Encode only the text-based columns
X = pd.DataFrame()
for col in categorical_features:
    le = LabelEncoder()
    X[col] = le.fit_transform(df[col])
    feature_encoders[col] = le

# Add the numeric columns directly to our X (Features) dataset
X['suicide'] = df['suicide']
X['nkill'] = df['nkill']
X['nwound'] = df['nwound']

# Encode the Target variable (Attack Type) for y
target_encoder = LabelEncoder()
y = target_encoder.fit_transform(df['attacktype1_txt'])

print("Training Advanced Model with 6 Features...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train the Random Forest Model
model = RandomForestClassifier(n_estimators=50, random_state=42)
model.fit(X_train, y_train)

print("Saving models to /models directory...")
os.makedirs("models", exist_ok=True)
with open('models/attack_prediction_model.pkl', 'wb') as f:
    pickle.dump(model, f)
with open('models/feature_encoders.pkl', 'wb') as f:
    pickle.dump(feature_encoders, f)
with open('models/target_encoder.pkl', 'wb') as f:
    pickle.dump(target_encoder, f)

print("Advanced Model training complete! The new .pkl files are ready.")