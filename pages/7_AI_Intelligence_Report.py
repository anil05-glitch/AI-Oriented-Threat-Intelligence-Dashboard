import streamlit as st
import pandas as pd
from utils.data_loader import load_data

st.set_page_config(page_title="Data Explorer", page_icon="📊", layout="wide")

st.title("📊 Advanced Data Explorer")
st.write("Filter, explore, and export raw intelligence data for deep-dive analysis.")

df = load_data()

if not df.empty:
    st.divider()
    
    # --- Sidebar Filtering Engine ---
    st.sidebar.markdown("### 🔍 Advanced Filters")
    
    # 1. Region Filter
    regions = st.sidebar.multiselect(
        "Select Region(s)", 
        sorted(df['region_txt'].dropna().unique().tolist())
    )
    if regions:
        df = df[df['region_txt'].isin(regions)]
        
    # 2. Country Filter (Dynamically updates based on Region)
    countries = st.sidebar.multiselect(
        "Select Country(s)", 
        sorted(df['country_txt'].dropna().unique().tolist())
    )
    if countries:
        df = df[df['country_txt'].isin(countries)]
        
    # 3. Attack Type Filter
    attack_types = st.sidebar.multiselect(
        "Select Attack Type(s)", 
        sorted(df['attacktype1_txt'].dropna().unique().tolist())
    )
    if attack_types:
        df = df[df['attacktype1_txt'].isin(attack_types)]

    # 4. Target Type Filter
    target_types = st.sidebar.multiselect(
        "Select Target Type(s)", 
        sorted(df['targtype1_txt'].dropna().unique().tolist())
    )
    if target_types:
        df = df[df['targtype1_txt'].isin(target_types)]

    # --- Main Display ---
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"**Showing {len(df):,} records** based on current filters.")
    
    # Display the interactive dataframe
    # Using specific columns so it isn't too cluttered
    display_cols = ['iyear', 'country_txt', 'city', 'attacktype1_txt', 'targtype1_txt', 'weaptype1_txt', 'gname', 'nkill', 'nwound']
    
    st.dataframe(
        df[display_cols], 
        use_container_width=True, 
        height=500,
        hide_index=True
    )
    
    # --- CSV Export Functionality ---
    st.divider()
    st.markdown("### Export Data")
    
    # Cache the conversion so it doesn't slow down the app every time a filter changes
    @st.cache_data
    def convert_df_to_csv(data_frame):
        return data_frame.to_csv(index=False).encode('utf-8')

    csv_data = convert_df_to_csv(df[display_cols])
    
    st.download_button(
        label="📥 Download Filtered Data as CSV",
        data=csv_data,
        file_name='GTD_Filtered_Export.csv',
        mime='text/csv',
        type="primary"
    )

else:
    st.error("Data could not be loaded. Please check your data folder.")