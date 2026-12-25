import streamlit as st
import pickle
import numpy as np

st.set_page_config(page_title="Attack Prediction", page_icon="🤖", layout="wide")
st.title("🤖 Attack Type Prediction")
st.write("Predict the most likely type of attack based on geographical and tactical features.")

try:
    # Load the newly trained models
    with open('models/attack_prediction_model.pkl', 'rb') as f:
        model = pickle.load(f)
    with open('models/feature_encoders.pkl', 'rb') as f:
        encoders = pickle.load(f)
    with open('models/target_encoder.pkl', 'rb') as f:
        target_encoder = pickle.load(f)

    # --- Create the Form UI ---
    with st.form("prediction_form"):
        col1, col2 = st.columns(2)

        with col1:
            region = st.selectbox("🌍 Region", encoders['region_txt'].classes_)
            weapon = st.selectbox("🧨 Weapon Type", encoders['weaptype1_txt'].classes_)
            target = st.selectbox("🎯 Target Type", encoders['targtype1_txt'].classes_)

        with col2:
            suicide_input = st.selectbox("💣 Suicide Attack?", ["No", "Yes"])
            num_fatalities = st.number_input("💀 Number of Fatalities", min_value=0, step=1, value=0)
            num_injured = st.number_input("🤕 Number of Injured", min_value=0, step=1, value=0)
            st.markdown("<br>", unsafe_allow_html=True) # Spacing alignment
            
        submitted = st.form_submit_button("🚀 Predict Attack Type")

    # --- Process the Prediction ---
    if submitted:
        # 1. Encode the text inputs
        reg_enc = encoders['region_txt'].transform([region])[0]
        weap_enc = encoders['weaptype1_txt'].transform([weapon])[0]
        tar_enc = encoders['targtype1_txt'].transform([target])[0]
        
        # 2. Convert Suicide to 1 or 0
        suicide_val = 1 if suicide_input == "Yes" else 0

        # 3. Combine into the exact order the model was trained on
        # Order: ['region_txt', 'targtype1_txt', 'weaptype1_txt', 'suicide', 'nkill', 'nwound']
        input_data = [[reg_enc, tar_enc, weap_enc, suicide_val, num_fatalities, num_injured]]

        # 4. Make Prediction and get Probabilities (Confidence)
        prediction_encoded = model.predict(input_data)
        prediction_decoded = target_encoder.inverse_transform(prediction_encoded)[0]
        
        # Get the highest probability score for the confidence metric
        probabilities = model.predict_proba(input_data)[0]
        confidence = np.max(probabilities) * 100

        # --- Display Results ---
        st.divider()
        st.success(f"Predicted Attack Type: **{prediction_decoded}**")
        
        st.markdown("Prediction Confidence")
        st.markdown(f"<h2 style='font-weight: bold;'>{confidence:.2f}%</h2>", unsafe_allow_html=True)

except FileNotFoundError:
    st.error("Model files not found. Please run `train_attack_model.py` in your terminal to generate the new files.")