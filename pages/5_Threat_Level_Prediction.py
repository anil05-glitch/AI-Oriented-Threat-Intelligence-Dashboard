import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from utils.data_loader import load_data

st.set_page_config(page_title="Threat Level Prediction", page_icon="🚨", layout="wide")

st.title("🚨 Threat Level Assessment")
st.write("This module calculates the current threat severity of a selected region based on historical attack volume and casualty metrics.")

df = load_data()

if not df.empty:
    st.divider()
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Assessment Parameters")
        # Select country, defaulting to India if available
        country = st.selectbox("Select Country to Assess", sorted(df['country_txt'].dropna().unique()), index=sorted(df['country_txt'].dropna().unique()).index("India") if "India" in df['country_txt'].unique() else 0)
        
        country_data = df[df['country_txt'] == country]
        
        # Calculate yearly statistics
        yearly_stats = country_data.groupby('iyear').agg(
            incidents=('iyear', 'count'),
            fatalities=('nkill', 'sum'),
            injured=('nwound', 'sum')
        ).reset_index()
        
        # Define the Threat Score Formula
        # (1 point per incident) + (3 points per fatality) + (1 point per injury)
        yearly_stats['threat_score'] = yearly_stats['incidents'] + (yearly_stats['fatalities'] * 3) + yearly_stats['injured']
        
        # Calculate the average score over the last 10 recorded years for that country
        recent_years = yearly_stats.tail(10)
        avg_score = recent_years['threat_score'].mean() if not recent_years.empty else 0
        
        # Determine Threat Level and Colors
        if avg_score < 50:
            level = "Low"
            color = "#00CC96" # Green
        elif avg_score < 250:
            level = "Elevated"
            color = "#FECB52" # Yellow
        elif avg_score < 1000:
            level = "High"
            color = "#FFA15A" # Orange
        else:
            level = "Severe"
            color = "#EF553B" # Red
            
        st.info(f"**Methodology:** The Threat Score is calculated using a weighted formula of historical incidents, fatalities, and injuries over recent years.")
        
        st.metric("Recent Average Annual Incidents", f"{int(recent_years['incidents'].mean()) if not recent_years.empty else 0}")
        st.metric("Recent Average Annual Casualties", f"{int(recent_years['fatalities'].mean() + recent_years['injured'].mean()) if not recent_years.empty else 0}")

    with col2:
        st.subheader(f"Calculated Threat Level: {country}")
        
        # Build the Plotly Gauge Chart
        fig_gauge = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = avg_score,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': f"<b>{level} THREAT</b>", 'font': {'size': 24, 'color': color}},
            gauge = {
                'axis': {'range': [None, 2000], 'tickwidth': 1, 'tickcolor': "darkblue"},
                'bar': {'color': color},
                'bgcolor': "white",
                'borderwidth': 2,
                'bordercolor': "gray",
                'steps': [
                    {'range': [0, 50], 'color': 'rgba(0, 204, 150, 0.2)'},
                    {'range': [50, 250], 'color': 'rgba(254, 203, 82, 0.2)'},
                    {'range': [250, 1000], 'color': 'rgba(255, 161, 90, 0.2)'},
                    {'range': [1000, 2000], 'color': 'rgba(239, 85, 59, 0.2)'}
                ],
            }
        ))
        
        fig_gauge.update_layout(height=400, margin=dict(l=20, r=20, t=50, b=20))
        st.plotly_chart(fig_gauge, use_container_width=True)

        with st.expander("📊 How to understand the Gauge Chart"):
            st.markdown("""
            * The needle shows the **Average Threat Score** calculated over the most recent 10 years of recorded data.
            * **Green Zone (0-50):** Low threat environment. Historically very few incidents or casualties.
            * **Yellow Zone (50-250):** Elevated threat. Regular incidents occur, but mass-casualty events are rare.
            * **Orange Zone (250-1000):** High threat. Frequent attacks with significant fatalities and injuries.
            * **Red Zone (1000+):** Severe threat. Indicates an active conflict zone or a severe, ongoing terrorist campaign.
            """)

    st.divider()
    
    # Show Historical Trend for Context
    st.subheader(f"Historical Threat Score Trend ({country})")
    
    # --- NEW: Specific Explanation for the Trend Chart ---
    with st.expander("📈 How to interpret this trend chart"):
        st.markdown("""
        * **The X-Axis (Bottom):** Shows the timeline of years from the first recorded incident to the last.
        * **The Y-Axis (Left):** Shows the total Threat Score for that specific year. Remember, this score heavily weighs fatalities (3 points each) along with injuries and total incidents (1 point each).
        * **Spikes (High Peaks):** A sudden upward jump indicates a year with a major mass-casualty attack, or the outbreak of a severe conflict/insurgency. 
        * **Drops (Low Valleys):** Downward trends indicate periods of successful counter-terrorism efforts, peace treaties, or a general decrease in violent activity.
        * **Chart Color:** The color of the graph matches the **Current Threat Level** (from the gauge above) to remind you of the country's recent baseline.
        """)
    
    if not yearly_stats.empty:
        fig_trend = px.area(
            yearly_stats, 
            x="iyear", 
            y="threat_score", 
            markers=True,
            labels={"iyear": "Year", "threat_score": "Threat Score"}
        )
        fig_trend.update_traces(line_color=color, fillcolor=color)
        fig_trend.update_layout(margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_trend, use_container_width=True)
    else:
        st.write("No historical data available for trend analysis.")
else:
    st.error("Data could not be loaded.")