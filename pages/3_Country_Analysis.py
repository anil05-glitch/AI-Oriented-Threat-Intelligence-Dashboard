import streamlit as st
import plotly.express as px
from utils.data_loader import load_data

st.title("🌎 Country Analysis")

df = load_data()

if not df.empty:
    # --- Sidebar ---
    st.sidebar.markdown("Select Country")
    country_list = sorted(df['country_txt'].dropna().unique().tolist())
    
    # Default to Afghanistan if it exists, otherwise the first country in the list
    default_index = country_list.index("Afghanistan") if "Afghanistan" in country_list else 0
    selected_country = st.sidebar.selectbox("", country_list, index=default_index)

    # Filter data for the selected country
    country_df = df[df['country_txt'] == selected_country]

    # --- Header & Metrics ---
    st.subheader(f"Intelligence Report : {selected_country}")
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Incidents", f"{len(country_df):,}")
    m2.metric("Fatalities", f"{int(country_df['nkill'].sum()):,}")
    m3.metric("Injured", f"{int(country_df['nwound'].sum()):,}")
    m4.metric("Groups", f"{country_df['gname'].nunique():,}")

    st.divider()

    # --- First Row of Charts ---
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Attacks Over Years**")
        yearly_attacks = country_df.groupby("iyear").size().reset_index(name="Attacks")
        fig_years = px.line(yearly_attacks, x="iyear", y="Attacks", markers=True)
        fig_years.update_layout(xaxis_title="", margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_years, use_container_width=True)

    with col2:
        st.markdown("**Attack Types**")
        attack_types = country_df['attacktype1_txt'].value_counts().reset_index()
        attack_types.columns = ['Attack Type', 'Count']
        fig_pie = px.pie(attack_types, names='Attack Type', values='Count')
        fig_pie.update_layout(margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_pie, use_container_width=True)

    # --- Second Row of Charts ---
    col3, col4 = st.columns(2)

    with col3:
        st.markdown("**Top Terrorist Organizations**")
        top_groups = country_df['gname'].value_counts().head(10).reset_index()
        top_groups.columns = ['gname', 'Attacks']
        # Sort ascending so the largest bar appears at the top of the horizontal chart
        top_groups = top_groups.sort_values('Attacks', ascending=True) 
        
        fig_groups = px.bar(top_groups, x='Attacks', y='gname', orientation='h')
        fig_groups.update_layout(yaxis_title="gname", margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_groups, use_container_width=True)

    with col4:
        st.markdown("**Weapon Types**")
        top_weapons = country_df['weaptype1_txt'].value_counts().head(10).reset_index()
        top_weapons.columns = ['weaptype1_txt', 'Count']
        
        fig_weapons = px.bar(top_weapons, x='weaptype1_txt', y='Count')
        fig_weapons.update_layout(xaxis_title="weaptype1_txt", margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_weapons, use_container_width=True)

    st.divider()

    # --- Incident Details Table ---
    st.subheader("Incident Details")
    
    # Select specific columns to display to match the screenshot
    table_columns = ['iyear', 'city', 'attacktype1_txt', 'targtype1_txt', 'weaptype1_txt', 'gname']
    st.dataframe(country_df[table_columns], use_container_width=True, hide_index=True)