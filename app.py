import streamlit as st
import geopandas as gpd
import matplotlib.pyplot as plt
from streamlit_folium import st_folium
import folium

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="OpenStreetMap GIS Analysis Dashboard",
    layout="wide"
)

# --------------------------------------------------
# STYLING
# --------------------------------------------------

st.markdown("""
<style>
.block-container {
    padding-top: 1rem;
}

div[data-testid="metric-container"] {
    border: 1px solid #d9d9d9;
    padding: 10px;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("OpenStreetMap GIS Analysis Dashboard")
st.write(
    "Interactive visualization and spatial analysis of OpenStreetMap data."
)

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("GIS Dashboard")

layer_choice = st.sidebar.selectbox(
    "Select Layer",
    ["Roads", "Buildings", "Railways", "Waterways"]
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data(layer_name):

    layer_map = {
        "Roads": "gis_osm_roads_free_1",
        "Buildings": "gis_osm_buildings_a_free_1",
        "Railways": "gis_osm_railways_free_1",
        "Waterways": "gis_osm_waterways_free_1"
    }

    return gpd.read_file(
        r"C:\Users\ATS\Downloads\india-210101-free.shp.zip",
        layer=layer_map[layer_name],
        rows=5000
    )

with st.spinner("Loading data..."):
    gdf = load_data(layer_choice)

# --------------------------------------------------
# FILTER
# --------------------------------------------------

if "fclass" in gdf.columns:

    selected_type = st.sidebar.selectbox(
        "Feature Type",
        sorted(gdf["fclass"].dropna().unique())
    )

    filtered_gdf = gdf[gdf["fclass"] == selected_type]

else:

    selected_type = "All"
    filtered_gdf = gdf

# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

col1, col2, col3, col4 = st.columns(4)

col1.metric("Records", len(filtered_gdf))
col2.metric("Attributes", len(filtered_gdf.columns))
col3.metric("Layer", layer_choice)
col4.metric("Feature Type", selected_type)

st.markdown("---")

# --------------------------------------------------
# MAP + ANALYTICS
# --------------------------------------------------

left_col, right_col = st.columns([3, 1])

with left_col:

    st.subheader("Spatial View")

    if len(filtered_gdf) > 0:

        try:
            center = [
                filtered_gdf.geometry.iloc[0].centroid.y,
                filtered_gdf.geometry.iloc[0].centroid.x
            ]

            m = folium.Map(
                location=center,
                zoom_start=12
            )

            folium.GeoJson(
                filtered_gdf.head(200)
            ).add_to(m)

            st_folium(
                m,
                width=None,
                height=650
            )

        except Exception as e:
            st.error(f"Map Error: {e}")

with right_col:

    st.subheader("Analytics")

    st.write("Current Layer")
    st.write(layer_choice)

    st.write("Total Records")
    st.write(len(filtered_gdf))

    if "fclass" in filtered_gdf.columns:

        counts = (
            filtered_gdf["fclass"]
            .value_counts()
            .head(10)
        )

        if len(counts) > 0:

            fig, ax = plt.subplots(figsize=(4, 3))

            counts.plot(
                kind="bar",
                ax=ax
            )

            plt.xticks(rotation=45)

            st.pyplot(fig)

# --------------------------------------------------
# DATA TABLE
# --------------------------------------------------

st.markdown("---")

with st.expander("Dataset Preview"):

    st.dataframe(
        filtered_gdf.head(20),
        use_container_width=True
    )

# --------------------------------------------------
# DOWNLOAD BUTTON
# --------------------------------------------------

csv = filtered_gdf.to_csv(index=False)

st.download_button(
    label="Download Filtered Data",
    data=csv,
    file_name="filtered_data.csv",
    mime="text/csv"
)
