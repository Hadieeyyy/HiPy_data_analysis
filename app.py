import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st


MEASUREMENT_NAMES = [
    "radius",
    "texture",
    "perimeter",
    "area",
    "smoothness",
    "compactness",
    "concavity",
    "concave_points",
    "symmetry",
    "fractal_dimension",
]
COLUMNS = ["id", "diagnosis"] + [
    f"{name}_{suffix}"
    for suffix in ("mean", "se", "worst")
    for name in MEASUREMENT_NAMES
]


@st.cache_data
def load_data():
    data = pd.read_csv("data.csv", header=None, names=COLUMNS)
    data = data.dropna(how="all")
    data["Diagnosis"] = data["diagnosis"].map(
        {"B": "Benign", "M": "Malignant"}
    )
    return data


st.set_page_config(
    page_title="Wisconsin Breast Cancer Analysis Dashboard",
    page_icon="cancer-ribbon.png",
    layout="wide",
)
st.title("Wisconsin Breast Cancer Analysis Dashboard")
st.markdown(
    '<p style="margin-top: 1.25rem; margin-bottom: 1.5rem;">'
    "This dashboard explores 569 tumor samples. Each row is one sample, "
    "and each sample has a diagnosis: benign means the tumor is considered "
    "non-cancerous, while malignant means it is cancerous."
    "</p>",
    unsafe_allow_html=True,
)

data = load_data()

st.markdown("### What was measured?")
st.write(
    "Ten features describe the shape and texture of cell nuclei. "
    "For each feature, the data contains three values: "
    "**mean** (the typical value), **se** (how much the values vary), "
    "and **worst** (the largest value). For example, `radius_mean` is "
    "the typical radius, while `radius_worst` is the largest observed radius."
)

feature_meanings = {
    "Size": "`radius`, `perimeter`, and `area` describe how large a cell nucleus is.",
    "Shape": "`smoothness`, `compactness`, and `concavity` describe how regular or uneven its boundary is.",
    "Texture & complexity": "`texture`, `symmetry`, and `fractal_dimension` describe surface variation and boundary complexity.",
}
for label, text in feature_meanings.items():
    st.markdown(f"**{label}:** {text}")

st.markdown(
    """
    <div style="
        margin: 1.2rem 0;
        padding: 0.8rem 1rem;
        border: 3px solid #171717;
        background: #fff8fa;
        box-shadow: 5px 5px 0 #171717;
    ">
    <strong>How to use this page:</strong>
    choose a diagnosis below. Every chart will update to show only that selection.
    “All diagnoses” lets you compare benign and malignant samples.
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <style>
    :root {
        --orange: #ec6a8a;
        --orange-light: #f7b7c9;
        --white: #fff8fa;
        --ink: #171717;
        --cream: #fff8fa;
    }

    .stApp {
        background:
            linear-gradient(var(--ink) 1px, transparent 1px),
            linear-gradient(90deg, var(--ink) 1px, transparent 1px),
            var(--orange-light);
        background-size: 32px 32px;
        color: var(--ink);
        padding: 24px;
    }

    [data-testid="stAppViewContainer"] > .main {
        background: transparent;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        max-width: 1120px;
        margin: 0 auto;
        padding: 2.5rem 3rem 3.5rem;
        background: var(--white);
        border: 4px solid var(--ink);
        box-shadow: 10px 10px 0 var(--ink);
        border-radius: 0;
    }

    h1, h2, h3, p, label, span {
        color: var(--ink) !important;
    }

    h1 {
        display: inline-block;
        background: var(--orange);
        border: 4px solid var(--ink);
        box-shadow: 8px 8px 0 var(--ink);
        padding: 0.65rem 1rem;
        margin-top: 0;
        margin-bottom: 2rem;
        text-transform: uppercase;
        letter-spacing: -0.04em;
    }

    h2, h3 {
        border-bottom: 4px solid var(--ink);
        width: fit-content;
        margin-top: 1.5rem;
        padding-bottom: 0.15rem;
    }

    [data-testid="stSelectbox"] {
        background: var(--cream);
        border: 3px solid var(--ink);
        box-shadow: 6px 6px 0 var(--ink);
        padding: 0.45rem 0.7rem;
    }

    [data-testid="stMetric"] {
        background: var(--white);
        border: 4px solid var(--ink);
        box-shadow: 7px 7px 0 var(--ink);
        padding: 1rem;
    }

    [data-testid="stMetricValue"] {
        color: var(--ink) !important;
        font-weight: 900;
    }

    [data-testid="stMetricLabel"] {
        font-weight: 800;
        text-transform: uppercase;
    }

    [data-testid="stPlotlyChart"],
    [data-testid="stImage"],
    [data-testid="stArrowVegaLiteChart"],
    [data-testid="stPyplot"] {
        background: var(--white);
        border: 4px solid var(--ink);
        box-shadow: 8px 8px 0 var(--ink);
        padding: 0.5rem;
    }

    [data-testid="stCaptionContainer"] {
        margin-top: 2rem;
        border: 3px solid var(--ink);
        background: var(--orange);
        box-shadow: 5px 5px 0 var(--ink);
        padding: 0.6rem 0.8rem;
        font-weight: 800;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

diagnosis_choice = st.selectbox(
    "Choose a diagnosis",
    ["All diagnoses", "Benign", "Malignant"],
)

if diagnosis_choice == "All diagnoses":
    filtered = data
else:
    filtered = data[data["Diagnosis"] == diagnosis_choice]

st.subheader("Key numbers")
columns = st.columns(4)
columns[0].metric("Rows shown", len(filtered))
columns[1].metric("Benign", int((filtered["Diagnosis"] == "Benign").sum()))
columns[2].metric("Malignant", int((filtered["Diagnosis"] == "Malignant").sum()))
columns[3].metric(
    "Average area",
    f"{filtered['area_mean'].mean():.1f}",
)

st.subheader("How many samples are in the selection?")
st.write(
    "This bar chart gives a simple count of the benign and malignant samples "
    "currently shown. It is the fastest way to check the size of a group."
)

diagnosis_counts = filtered["Diagnosis"].value_counts().reindex(
    ["Benign", "Malignant"], fill_value=0
)
fig, ax = plt.subplots(figsize=(8, 4))
bars = ax.bar(
    diagnosis_counts.index,
    diagnosis_counts.values,
    color=["#a8d5ba", "#ec6a8a"],
    edgecolor="#171717",
    linewidth=2,
)
ax.set_xlabel("Diagnosis")
ax.set_ylabel("Number of samples")
ax.set_facecolor("#fff8fa")
ax.spines[["top", "right"]].set_visible(False)
ax.spines[["bottom", "left"]].set_color("#171717")
ax.spines[["bottom", "left"]].set_linewidth(2)
ax.grid(axis="y", color="#171717", alpha=0.12)
for bar, count in zip(bars, diagnosis_counts.values):
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 8,
        str(count),
        ha="center",
        va="bottom",
        fontweight="bold",
    )
st.pyplot(fig)
plt.close(fig)

st.subheader("How is texture distributed?")
st.write(
    "This histogram shows how typical texture values are spread. "
    "Each bar counts samples within a range of values; a taller bar means "
    "more samples have that kind of texture."
)

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.hist(
    filtered["texture_mean"],
    bins=20,
    color="#ec6a8a",
    edgecolor="#171717",
    linewidth=1.5,
)
ax.set_xlabel("Mean texture")
ax.set_ylabel("Number of samples")
ax.set_facecolor("#fff8fa")
ax.spines[["top", "right"]].set_visible(False)
ax.spines[["bottom", "left"]].set_color("#171717")
ax.spines[["bottom", "left"]].set_linewidth(2)
ax.grid(axis="y", color="#171717", alpha=0.15)
st.pyplot(fig)
plt.close(fig)

st.subheader("How do radius and area relate?")
st.write(
    "This scatter plot compares mean radius and mean area. "
    "Points higher and farther to the right tend to come from larger samples."
)

fig, ax = plt.subplots(figsize=(8, 5))
colors = {"Benign": "#a8d5ba", "Malignant": "#ec6a8a"}
for diagnosis in filtered["Diagnosis"].dropna().unique():
    group = filtered[filtered["Diagnosis"] == diagnosis]
    ax.scatter(
        group["radius_mean"],
        group["area_mean"],
        s=30,
        alpha=0.65,
        label=diagnosis,
        color=colors[diagnosis],
        edgecolors="#171717",
        linewidths=0.6,
    )
ax.set_xlabel("Mean radius")
ax.set_ylabel("Mean area")
ax.set_facecolor("#fff8fa")
ax.spines[["top", "right"]].set_visible(False)
ax.spines[["bottom", "left"]].set_color("#171717")
ax.spines[["bottom", "left"]].set_linewidth(2)
ax.grid(color="#171717", alpha=0.12)
ax.legend(title="Diagnosis")
st.pyplot(fig)
plt.close(fig)

st.subheader("How does area differ by diagnosis?")
st.write(
    "This box plot summarizes the middle 50% of mean area for each visible "
    "diagnosis. The line inside the box is the median, while the whiskers "
    "show the surrounding range."
)

visible_diagnoses = [
    diagnosis
    for diagnosis in ["Benign", "Malignant"]
    if diagnosis in filtered["Diagnosis"].unique()
]
area_groups = [
    filtered.loc[filtered["Diagnosis"] == diagnosis, "area_mean"].dropna()
    for diagnosis in visible_diagnoses
]

if area_groups:
    fig, ax = plt.subplots(figsize=(8, 5))
    box = ax.boxplot(
        area_groups,
        tick_labels=visible_diagnoses,
        patch_artist=True,
        medianprops={"color": "#171717", "linewidth": 2.5},
        whiskerprops={"color": "#171717", "linewidth": 1.5},
        capprops={"color": "#171717", "linewidth": 1.5},
    )
    box_colors = [
        "#a8d5ba" if diagnosis == "Benign" else "#ec6a8a"
        for diagnosis in visible_diagnoses
    ]
    for patch, color in zip(box["boxes"], box_colors):
        patch.set_facecolor(color)
        patch.set_edgecolor("#171717")
        patch.set_linewidth(2)
    ax.set_xlabel("Diagnosis")
    ax.set_ylabel("Mean area")
    ax.set_facecolor("#fff8fa")
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["bottom", "left"]].set_color("#171717")
    ax.spines[["bottom", "left"]].set_linewidth(2)
    ax.grid(axis="y", color="#171717", alpha=0.12)
    st.pyplot(fig)
    plt.close(fig)

st.caption(
    "Tip: this app describes patterns in the data and is not a medical diagnostic tool."
)
