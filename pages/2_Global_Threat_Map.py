import streamlit as st
import plotly.express as px
from utils.data_loader import load_data

st.title("🌍 Global Threat Map")

df = load_data()

if not df.empty:
    # --- Sidebar Filters ---
    st.sidebar.markdown("### Filters")
    
    # Create a list of years for the dropdown, starting with "All"
    year_list = ["All"] + sorted(df['iyear'].dropna().unique().astype(int).astype(str).tolist())
    selected_year = st.sidebar.selectbox("Year", year_list)
    
    # Apply the year filter
    if selected_year != "All":
        filtered_df = df[df['iyear'] == int(selected_year)]
    else:
        filtered_df = df
        
    # Drop rows missing latitude or longitude so Plotly doesn't crash
    map_data = filtered_df.dropna(subset=['latitude', 'longitude'])

    # --- Plotly Geo Scatter Map ---
    # To keep performance smooth when "All" is selected, we limit to 10,000 points. 
    # If a specific year is selected, it shows all points for that year.
    if selected_year == "All" and len(map_data) > 10000:
        map_data = map_data.sample(10000, random_state=42)

    fig = px.scatter_geo(
        map_data,
        lat="latitude",
        lon="longitude",
        color="attacktype1_txt",
        hover_name="country_txt",
        hover_data={
            "attacktype1_txt": True,
            "latitude": True,
            "longitude": True,
            "city": True,
            "gname": True,
            "nkill": True
        },
        projection="natural earth", 
    )
    
    # Styling the map to match the white background and black borders in your screenshot
    fig.update_geos(
        showcountries=True,
        countrycolor="Black",
        showcoastlines=True,
        coastlinecolor="Black",
        showland=True,
        landcolor="white",
        oceancolor="white"
    )
    
    fig.update_layout(
        margin={"r":0,"t":0,"l":0,"b":0},
        legend_title_text='attacktype1_txt',
        height=600
    )
    
    # Display the map in Streamlit
    st.plotly_chart(fig, use_container_width=True)