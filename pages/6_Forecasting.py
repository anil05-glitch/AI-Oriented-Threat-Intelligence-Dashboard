import streamlit as st
import pandas as pd
from prophet import Prophet
from prophet.plot import plot_plotly
from utils.data_loader import load_data
import warnings

# Ignore Prophet warnings for a cleaner output
warnings.filterwarnings('ignore')

st.set_page_config(page_title="Forecasting", page_icon="📈", layout="wide")

st.title("📈 Time-Series Attack Forecasting")
st.write("This module uses the Prophet machine learning library to forecast future terrorist attack frequencies based on historical data.")

df = load_data()

if not df.empty:
    st.divider()
    
    # --- Sidebar Controls ---
    st.sidebar.markdown("### Forecast Parameters")
    
    # Country Selection (Include 'Global' as the first option)
    country_list = ["Global"] + sorted(df['country_txt'].dropna().unique().tolist())
    # Default to India if it exists, otherwise Global
    default_index = country_list.index("India") if "India" in country_list else 0
    selected_country = st.sidebar.selectbox("Select Region", country_list, index=default_index)
    
    # Forecast Horizon Slider
    forecast_years = st.sidebar.slider("Years to Forecast into the Future", min_value=1, max_value=20, value=5, step=1)
    
    # --- Data Preparation ---
    if selected_country == "Global":
        analysis_df = df
        st.subheader("Global Attack Frequency Forecast")
    else:
        analysis_df = df[df['country_txt'] == selected_country]
        st.subheader(f"Attack Frequency Forecast: {selected_country}")
    
    # Group data by year to get total incidents per year
    yearly_data = analysis_df.groupby('iyear').size().reset_index(name='incidents')
    
    # Prophet requires columns to be named 'ds' (datestamp) and 'y' (target value)
    # We convert the year integer into a datetime object (e.g., 2017 becomes 2017-01-01)
    yearly_data['ds'] = pd.to_datetime(yearly_data['iyear'], format='%Y')
    yearly_data['y'] = yearly_data['incidents']
    
    # Check if we have enough data to make a reliable forecast
    if len(yearly_data) < 5:
        st.warning(f"Not enough historical data to generate a reliable forecast for {selected_country}. Please select a region with more recorded incidents.")
    else:
        # --- Train Prophet Model & Predict ---
        with st.spinner(f"Training Prophet ML model for {selected_country}..."):
            # Initialize the model
            m = Prophet(yearly_seasonality=False, weekly_seasonality=False, daily_seasonality=False)
            
            # Fit the model to our historical data
            m.fit(yearly_data[['ds', 'y']])
            
            # Create a future dataframe for the specified number of years
            # 'YS' means Year Start frequency
            future = m.make_future_dataframe(periods=forecast_years, freq='YS') 
            
            # Generate the forecast
            forecast = m.predict(future)
            
        # --- Visualization ---
        # Use Prophet's built-in Plotly integration for interactive charts
        fig = plot_plotly(m, forecast)
        
        # Update layout to match dashboard styling
        fig.update_layout(
            xaxis_title="Year",
            yaxis_title="Number of Incidents",
            margin=dict(l=0, r=0, t=30, b=0),
            hovermode="x unified"
        )
        # Style the actual data points (black dots) and the trend line (blue)
        fig.update_traces(marker=dict(size=4, color="black"), selector=dict(mode="markers"))
        
        st.plotly_chart(fig, use_container_width=True)
        
        # --- Explanation Section ---
        with st.expander("📊 How to read this forecast"):
            st.markdown("""
            * **Black Dots:** These represent the actual, historical number of attacks recorded in the Global Terrorism Database for that specific year.
            * **Solid Blue Line:** This is the AI's predicted trendline. Notice how it extends past the black dots into the future.
            * **Light Blue Shaded Area:** This represents the **Uncertainty Interval** (usually 80%). The wider this band is, the less certain the AI is about the exact number, but it expects the future values to fall somewhere inside this shaded region.
            """)
            
        # --- Raw Forecast Data Table ---
        with st.expander("🧮 View Raw Forecast Data"):
            st.write("The table below shows the exact predicted values (yhat) and the upper/lower bounds of the uncertainty interval.")
            
            # Clean up the output table for the user
            display_forecast = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].copy()
            display_forecast['ds'] = display_forecast['ds'].dt.year # Convert date back to just the year
            display_forecast.columns = ['Year', 'Predicted Incidents', 'Lower Bound', 'Upper Bound']
            
            # Round the numbers to whole integers since you can't have a fraction of an attack
            display_forecast['Predicted Incidents'] = display_forecast['Predicted Incidents'].round(0).astype(int)
            display_forecast['Lower Bound'] = display_forecast['Lower Bound'].round(0).astype(int)
            display_forecast['Upper Bound'] = display_forecast['Upper Bound'].round(0).astype(int)
            
            # Show only the future predicted years, sorted descending
            future_only = display_forecast.tail(forecast_years).sort_values(by="Year", ascending=False)
            st.dataframe(future_only, use_container_width=True, hide_index=True)

else:
    st.error("Data could not be loaded. Please ensure globalterrorism.csv is in the data folder.")