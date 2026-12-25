import pandas as pd
import streamlit as st
import os

@st.cache_data
def load_data():
    file_path = "data/globalterrorism.csv"
    
    if not os.path.exists(file_path):
        st.error(f"Data file not found at {file_path}. Please download it from Kaggle and place it in the 'data' folder.")
        return pd.DataFrame() 

    # Added 'city' and 'gname' for the map tooltips
    cols = ['iyear', 'country_txt', 'region_txt', 'latitude', 'longitude', 
            'attacktype1_txt', 'targtype1_txt', 'weaptype1_txt', 'nkill', 'nwound', 'city', 'gname']
    
    df = pd.read_csv(
        file_path,
        encoding="latin1",
        usecols=cols,
        low_memory=False
    )

    df["nkill"] = df["nkill"].fillna(0)
    df["nwound"] = df["nwound"].fillna(0)
    
    # Fill missing text data with 'Unknown' so the map doesn't drop those points
    df["city"] = df["city"].fillna("Unknown")
    df["gname"] = df["gname"].fillna("Unknown")

    return df