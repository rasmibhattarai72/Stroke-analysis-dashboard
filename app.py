import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(layout="wide", page_title="Stroke Analysis Dashboard")

st.markdown(
    """
    <style>
    /* Page Padding */
    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 1rem !important;
        padding-left: 3% !important;
        padding-right: 3% !important;
    }
    
    /* Main Heading */
    .main-title {
        text-align: center;
        margin-bottom: 1rem;
        font-size: 56px !important;
        font-weight: 800;
        color: inherit;
    }

    /* Filter Text: Now matches the Heading color exactly */
    .filter-text {
        font-size: 28px !important;
        font-weight: 600;
        color: inherit !important; 
        margin: 0;
        padding-top: 10px; /* Aligns vertically with the button */
    }

    /* Standard Sized Red Reset Button */
    div.stButton > button {
        background-color: #e74c3c !important;
        color: white !important;
        font-size: 18px !important;
        font-weight: bold !important;
        padding: 0.6rem 1.2rem !important;
        border-radius: 8px !important;
        border: none !important;
        transition: background-color 0.3s;
    }
    
    div.stButton > button:hover {
        background-color: #c0392b !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# Data Loading
@st.cache_data
def load_data():
    df = pd.read_csv("cleaned_stroke_data.csv")
    df["Stroke Status"] = df["stroke"].map({1: "Stroke", 0: "No Stroke"}).astype(str)
    return df


df = load_data()

# Filter State Management
if "filter_key" not in st.session_state:
    st.session_state.filter_key = 0
if "selected_smoke" not in st.session_state:
    st.session_state.selected_smoke = []


def reset_callback():
    st.session_state.selected_smoke = []
    st.session_state.filter_key += 1


# Header Section
st.markdown(
    "<h1 class='main-title'>Stroke Analysis Dashboard</h1>",
    unsafe_allow_html=True,
)

# Layout for Filter Text and Reset Button
col_off, col_filter, col_btn, col_end = st.columns([0.5, 5, 2, 0.5])

with col_filter:
    if st.session_state.selected_smoke:
        msg = f"Filtering for: {', '.join(st.session_state.selected_smoke)}"
    else:
        msg = "Showing Global Data"
    st.markdown(f"<p class='filter-text'>{msg}</p>", unsafe_allow_html=True)

with col_btn:
    st.markdown("<div style='height: 5px;'></div>", unsafe_allow_html=True)
    st.button("Reset All Filters", on_click=reset_callback)

st.markdown("<div style='height: 30px;'></div>", unsafe_allow_html=True)


color_map = {"No Stroke": "#0000FF", "Stroke": "#FFFFFF"}
TITLE_FONT_SIZE = 26
AXIS_FONT_SIZE = 18
LABEL_FONT_SIZE = 20
color_map_bp = {"No Stroke": "#0000FF", "Stroke": "#D3C3D3"}
# Dashboard Layout
row1_col1, spacer1, row1_col2 = st.columns([4, 0.5, 4])

smoke_counts = df["smoking_status"].value_counts().reset_index()
smoke_counts.columns = ["Smoking Habit", "Count"]

with row1_col1:
    fig_smoke = px.bar(
        smoke_counts,
        x="Smoking Habit",
        y="Count",
        title="1. Master Filter: Smoking Habits",
        color="Smoking Habit",
        color_discrete_sequence=px.colors.qualitative.Pastel,
        template="plotly_white",
    )
    fig_smoke.update_layout(
        title_font_size=TITLE_FONT_SIZE,
        xaxis=dict(title_font_size=LABEL_FONT_SIZE, tickfont_size=AXIS_FONT_SIZE),
        yaxis=dict(title_font_size=LABEL_FONT_SIZE, tickfont_size=AXIS_FONT_SIZE),
        showlegend=False,
        margin=dict(l=10, r=10, t=70, b=10),
    )
    event = st.plotly_chart(
        fig_smoke,
        on_select="rerun",
        selection_mode="points",
        key=f"smk_{st.session_state.filter_key}",
        use_container_width=True,
    )

if event and "selection" in event and event["selection"]["points"]:
    new_selection = [p["x"] for p in event["selection"]["points"]]
    if new_selection != st.session_state.selected_smoke:
        st.session_state.selected_smoke = new_selection
        st.rerun()

filtered_df = (
    df[df["smoking_status"].isin(st.session_state.selected_smoke)]
    if st.session_state.selected_smoke
    else df
)

with row1_col2:
    fig_age = px.histogram(
        filtered_df,
        x="age",
        color="Stroke Status",
        title="2. Age Distribution",
        barmode="overlay",
        color_discrete_map=color_map,
        category_orders={"Stroke Status": ["No Stroke", "Stroke"]},
        template="plotly_white",
    )
    fig_age.update_layout(
        title_font_size=TITLE_FONT_SIZE,
        xaxis=dict(title_font_size=LABEL_FONT_SIZE, tickfont_size=AXIS_FONT_SIZE),
        yaxis=dict(title_font_size=LABEL_FONT_SIZE, tickfont_size=AXIS_FONT_SIZE),
        legend=dict(font_size=AXIS_FONT_SIZE, x=0.75, y=0.95),
        margin=dict(l=10, r=10, t=70, b=10),
    )
    fig_age.update_traces(marker=dict(line=dict(width=1.5, color="black")), opacity=1.0)
    st.plotly_chart(fig_age, use_container_width=True)

st.markdown("<div style='height: 40px;'></div>", unsafe_allow_html=True)

row2_col1, spacer2, row2_col2 = st.columns([4, 0.5, 4])

with row2_col1:
    fig_glucose = px.box(
        filtered_df,
        x="Stroke Status",
        y="avg_glucose_level",
        color="Stroke Status",
        title="3. Glucose Risk Levels",
        color_discrete_map=color_map_bp,
        category_orders={"Stroke Status": ["No Stroke", "Stroke"]},
        template="plotly_white",
    )
    fig_glucose.update_layout(
        title_font_size=TITLE_FONT_SIZE,
        xaxis=dict(title_font_size=LABEL_FONT_SIZE, tickfont_size=AXIS_FONT_SIZE),
        yaxis=dict(title_font_size=LABEL_FONT_SIZE, tickfont_size=AXIS_FONT_SIZE),
        margin=dict(l=10, r=10, t=70, b=10),
    )
    fig_glucose.update_traces(
        hoverinfo="text",
        marker=dict(line=dict(width=1.5, color="black")),
        hovertemplate="<b>%{x}</b><br>Q3: %{q3:.2f}<br>Median: %{median:.2f}<br>Q1: %{q1:.2f}<extra></extra>",
    )
    st.plotly_chart(fig_glucose, use_container_width=True)

with row2_col2:
    fig_heat = px.density_heatmap(
        filtered_df,
        x="age",
        y="bmi",
        title="4. Population Density: Age vs BMI",
        color_continuous_scale="Viridis",
        template="plotly_white",
    )
    fig_heat.update_layout(
        title_font_size=TITLE_FONT_SIZE,
        xaxis=dict(title_font_size=LABEL_FONT_SIZE, tickfont_size=AXIS_FONT_SIZE),
        yaxis=dict(title_font_size=LABEL_FONT_SIZE, tickfont_size=AXIS_FONT_SIZE),
        coloraxis_colorbar=dict(tickfont_size=AXIS_FONT_SIZE),
        margin=dict(l=10, r=10, t=70, b=10),
    )
    st.plotly_chart(fig_heat, use_container_width=True)
