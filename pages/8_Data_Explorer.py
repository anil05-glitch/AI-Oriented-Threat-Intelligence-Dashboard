import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data_loader import load_data

st.set_page_config(page_title="Data Explorer", page_icon="📊", layout="wide")

st.title("📊 Interactive Data Matrix & Heatmap")
st.write("Uncover hidden patterns by comparing different categories. The darker the color, the higher the numbers!")

df = load_data()

if not df.empty:
    # Pre-process a column to count individual incidents easily
    df['Incident Count'] = 1

    # --- Sidebar Configuration ---
    st.sidebar.markdown("### ⚙️ 1. Filter Data")
    
    # NEW FEATURE: Year Range Filter
    min_year = int(df['iyear'].min())
    max_year = int(df['iyear'].max())
    selected_years = st.sidebar.slider(
        "📅 Select Year Range", 
        min_value=min_year, 
        max_value=max_year, 
        value=(min_year, max_year)
    )
    
    # Apply the year filter to the dataset
    df_filtered = df[(df['iyear'] >= selected_years[0]) & (df['iyear'] <= selected_years[1])]

    st.sidebar.markdown("### ⚙️ 2. Build Your Matrix")
    
    # NEW FEATURE: Plain English Category Labels
    category_mapping = {
        'Region': 'region_txt',
        'Attack Type': 'attacktype1_txt',
        'Target Type': 'targtype1_txt',
        'Weapon Type': 'weaptype1_txt'
    }
    
    x_axis_label = st.sidebar.selectbox("➡️ X-Axis (Columns across the bottom)", list(category_mapping.keys()), index=1)
    y_axis_label = st.sidebar.selectbox("⬇️ Y-Axis (Rows down the side)", list(category_mapping.keys()), index=0)
    
    # Get the actual database column names behind the scenes
    x_axis_col = category_mapping[x_axis_label]
    y_axis_col = category_mapping[y_axis_label]
    
    metric_options = {
        'Total Incidents (Attack Count)': 'Incident Count',
        'Number of Fatalities': 'nkill', 
        'Number of Injured': 'nwound'
    }
    selected_metric_label = st.sidebar.selectbox("📏 What do you want to measure?", list(metric_options.keys()))
    selected_metric_col = metric_options[selected_metric_label]

    # NEW FEATURE: Custom Color Themes
    color_theme = st.sidebar.selectbox(
        "🎨 Choose Color Theme", 
        ["Reds", "Blues", "Viridis", "Plasma", "Cividis"], 
        index=0
    )

    if x_axis_label == y_axis_label:
        st.warning("⚠️ Please select different categories for the X and Y axes to see a comparison.")
    else:
        # --- Generate Pivot Table ---
        pivot_df = pd.pivot_table(
            df_filtered, 
            values=selected_metric_col, 
            index=y_axis_col, 
            columns=x_axis_col, 
            aggfunc='sum'
        ).fillna(0)

        # --- Interactive Heatmap Visualization ---
        st.subheader(f"Comparing {selected_metric_label}: {y_axis_label} vs. {x_axis_label}")
        
        # NEW FEATURE: Built-in Help Guide
        with st.expander("💡 How to read this chart"):
            st.markdown(f"""
            * **What is this?** A Heatmap shows where the highest numbers are by using darker colors.
            * **How to use it:** Look at where a row and a column meet. If you hover your mouse over a square, it will show you the exact number.
            * **Your Current View:** You are currently looking at the **{selected_metric_label}** from **{selected_years[0]} to {selected_years[1]}**. The darkest squares show the highest overlaps between **{y_axis_label}** and **{x_axis_label}**.
            """)
        
        fig = px.imshow(
            pivot_df, 
            aspect="auto",
            color_continuous_scale=color_theme,
            labels=dict(x=x_axis_label, y=y_axis_label, color=selected_metric_label)
        )
        # Update axis titles to use the clean English labels
        fig.update_layout(
            xaxis_title=x_axis_label,
            yaxis_title=y_axis_label,
            margin=dict(l=0, r=0, t=30, b=0)
        )
        
        st.plotly_chart(fig, use_container_width=True)

        st.divider()

        # --- Raw Data View ---
        st.subheader("Raw Data Table")
        st.write("Prefer looking at numbers? Here is the exact data used to build the chart above.")
        st.dataframe(pivot_df, use_container_width=True)

        # --- CSV Export Functionality ---
        @st.cache_data
        def convert_df_to_csv(data_frame):
            return data_frame.reset_index().to_csv(index=False).encode('utf-8')

        csv_data = convert_df_to_csv(pivot_df)
        
        # Clean file name generation
        clean_file_name = f"Data_Export_{y_axis_label}_vs_{x_axis_label}.csv".replace(" ", "_")
        
        st.download_button(
            label="📥 Download This Table as CSV",
            data=csv_data,
            file_name=clean_file_name,
            mime='text/csv',
            type="primary"
        )

else:
    st.error("Data could not be loaded. Please check your data folder.")