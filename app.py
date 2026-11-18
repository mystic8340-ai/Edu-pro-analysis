
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# --------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="EduPro Learner Intelligence",
    page_icon="🎓",
    layout="wide"
)

# --------------------------------
# 2. LOAD DATASET
# --------------------------------

DATA_PATH = (
    Path(__file__).parent
    / "EduPro_Integrated.csv"
)
if not DATA_PATH.exists():
    # Public repository fallback with direct identifiers removed.
    DATA_PATH = Path(__file__).parent / "EduPro_Integrated_Public.csv"

def prepare_data(data):
    data = data.copy()
    # Clean column names
    data.columns = data.columns.str.strip()

    # Convert age to numeric
    data["Age"] = pd.to_numeric(
        data["Age"], errors="coerce"
    )

    # Convert transaction date when the uploaded data includes it
    if "TransactionDate" in data.columns:
        data["TransactionDate"] = pd.to_datetime(
            data["TransactionDate"],
            dayfirst=True,
            errors="coerce"
        )

    # Create age groups if they are missing
    if "AgeGroup" not in data.columns:
        bins = [0, 17, 25, 35, 45, float("inf")]
        labels = [
            "Below 18", "18-25", "26-35",
            "36-45", "46+"
        ]

        data["AgeGroup"] = pd.cut(
            data["Age"],
            bins=bins,
            labels=labels
        )

    return data


@st.cache_data
def load_data():
    return prepare_data(pd.read_csv(DATA_PATH))


try:
    df = load_data()
except FileNotFoundError:
    st.error(
        "EduPro_Integrated.csv was not found. "
        "Please check that it is inside the dataset folder."
    )
    st.stop()

# --------------------------------
# 3. DASHBOARD TITLE
# --------------------------------

st.title("🎓 EduPro Learner Intelligence Dashboard")

st.write(
    "Descriptive analysis of learner demographics, "
    "enrollment patterns and course preferences."
)

st.divider()

# --------------------------------
# 4. SIDEBAR FILTERS
# --------------------------------

st.sidebar.header("Dashboard Filters")

uploaded_files = st.sidebar.file_uploader(
    "Add dataset CSV file(s)",
    type=["csv"],
    accept_multiple_files=True,
    help=(
        "Upload CSV files with the same enrollment columns as the dashboard "
        "dataset. You can append them or use them instead of the current data."
    )
)

upload_mode = st.sidebar.radio(
    "Uploaded dataset behavior",
    ["Append to current dataset", "Use uploaded dataset only"],
    disabled=not uploaded_files
)
st.sidebar.caption("Uploaded data is used for this app session and does not overwrite the source CSV.")

if uploaded_files:
    required_upload_columns = {
        "TransactionID", "UserID", "CourseID", "Age", "Gender",
        "CourseCategory", "CourseLevel", "CourseType"
    }
    uploaded_dataframes = []

    for uploaded_file in uploaded_files:
        try:
            uploaded_file.seek(0)
            uploaded_data = pd.read_csv(uploaded_file)
            uploaded_data.columns = uploaded_data.columns.astype(str).str.strip()
            missing_columns = sorted(
                required_upload_columns - set(uploaded_data.columns)
            )

            if missing_columns:
                st.sidebar.error(
                    f"{uploaded_file.name} is missing required columns: "
                    f"{', '.join(missing_columns)}"
                )
                continue

            uploaded_dataframes.append(prepare_data(uploaded_data))
        except Exception as error:
            st.sidebar.error(f"Could not read {uploaded_file.name}: {error}")

    if uploaded_dataframes:
        uploaded_dataset = pd.concat(uploaded_dataframes, ignore_index=True)

        if upload_mode == "Append to current dataset":
            df = pd.concat([df, uploaded_dataset], ignore_index=True)
        else:
            df = uploaded_dataset

        st.sidebar.success(
            f"Loaded {len(uploaded_dataset):,} rows from "
            f"{len(uploaded_dataframes)} file(s)."
        )

age_options = sorted(
    df["AgeGroup"].dropna().astype(str).unique()
)

gender_options = sorted(
    df["Gender"].dropna().astype(str).unique()
)

category_options = sorted(
    df["CourseCategory"].dropna().astype(str).unique()
)

level_options = sorted(
    df["CourseLevel"].dropna().astype(str).unique()
)

selected_age = st.sidebar.multiselect(
    "Select Age Group",
    age_options,
    default=age_options
)

selected_gender = st.sidebar.multiselect(
    "Select Gender",
    gender_options,
    default=gender_options
)

selected_category = st.sidebar.multiselect(
    "Select Course Category",
    category_options,
    default=category_options
)

selected_level = st.sidebar.multiselect(
    "Select Course Level",
    level_options,
    default=level_options
)

# --------------------------------
# 5. APPLY FILTERS
# --------------------------------

filtered_df = df.copy()

if selected_age:
    filtered_df = filtered_df[
        filtered_df["AgeGroup"].astype(str).isin(selected_age)
    ]

if selected_gender:
    filtered_df = filtered_df[
        filtered_df["Gender"].isin(selected_gender)
    ]

if selected_category:
    filtered_df = filtered_df[
        filtered_df["CourseCategory"].isin(selected_category)
    ]

if selected_level:
    filtered_df = filtered_df[
        filtered_df["CourseLevel"].isin(selected_level)
    ]

# --------------------------------
# 6. OVERVIEW KPI CARDS
# --------------------------------

st.subheader("Platform Overview")

total_enrollments = filtered_df["TransactionID"].nunique()

total_learners = filtered_df["UserID"].nunique()

total_courses = filtered_df["CourseID"].nunique()

if total_learners > 0:
    average_enrollments = (
        total_enrollments / total_learners
    )
else:
    average_enrollments = 0

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Enrollments",
    f"{total_enrollments:,}"
)

col2.metric(
    "Enrolled Learners",
    f"{total_learners:,}"
)

col3.metric(
    "Courses with Enrollments",
    f"{total_courses:,}"
)

col4.metric(
    "Average Enrollments per Learner",
    f"{average_enrollments:.2f}"
)

st.divider()

# --------------------------------
# 7. LEARNER DEMOGRAPHIC OVERVIEW
# --------------------------------

st.divider()

st.subheader("Learner Demographic Overview")

# Count each learner only once
learner_data = filtered_df.drop_duplicates(
    subset="UserID"
).copy()

demographic_col1, demographic_col2, demographic_col3 = st.columns(3)

demographic_col1.metric(
    "Unique Learners",
    f"{learner_data['UserID'].nunique():,}"
)

demographic_col2.metric(
    "Average Learner Age",
    f"{learner_data['Age'].mean():.1f}"
    if learner_data["Age"].notna().any()
    else "N/A"
)

demographic_col3.metric(
    "Gender Categories",
    f"{learner_data['Gender'].nunique():,}"
)

# --------------------------------
# 8. AGE DISTRIBUTION
# --------------------------------

st.subheader("Age Distribution of Learners")

age_data = (
    learner_data.dropna(subset=["Age"])
    .groupby("Age")["UserID"]
    .nunique()
    .reset_index(name="Learners")
    .sort_values("Age")
)
age_data["AgeLabel"] = age_data["Age"].map(lambda age: f"{age:g}")

if not age_data.empty:

    age_chart = px.bar(
        age_data,
        x="AgeLabel",
        y="Learners",
        text="Learners",
        title="Unique Learners by Age",
        labels={
            "AgeLabel": "Learner Age (years)",
            "Learners": "Number of Learners"
        }
    )
    age_chart.update_traces(textposition="outside")
    age_chart.update_layout(
        xaxis=dict(
            type="category",
            categoryorder="array",
            categoryarray=age_data["AgeLabel"].tolist()
        ),
        yaxis=dict(rangemode="tozero"),
        bargap=0.18
    )

    st.plotly_chart(
        age_chart,
        use_container_width=True
    )

else:
    st.info("No learner records available for the selected filters.")

# --------------------------------
# 9. AGE GROUP DISTRIBUTION
# --------------------------------

st.subheader("Learners by Age Group")

age_group_data = (
    learner_data.groupby(
        "AgeGroup",
        observed=False
    )["UserID"]
    .nunique()
    .reset_index(name="Learners")
)

age_group_data["AgeGroup"] = (
    age_group_data["AgeGroup"].astype(str)
)

age_group_data = age_group_data[
    age_group_data["Learners"] > 0
]

if not age_group_data.empty:

    age_group_chart = px.bar(
        age_group_data,
        x="AgeGroup",
        y="Learners",
        text="Learners",
        title="Learner Distribution Across Age Groups"
    )

    st.plotly_chart(
        age_group_chart,
        use_container_width=True
    )

# --------------------------------
# 10. AGE-WISE ENROLLMENTS
# --------------------------------

st.subheader("Enrollments by Learner Age")

age_enrollment_data = (
    filtered_df.dropna(subset=["Age"])
    .groupby("Age")["TransactionID"]
    .nunique()
    .reset_index(name="Enrollments")
    .sort_values("Age")
)

age_enrollment_data["AgeLabel"] = age_enrollment_data["Age"].map(
    lambda age: f"{age:g}"
)

if not age_enrollment_data.empty:
    age_enrollment_chart = px.bar(
        age_enrollment_data,
        x="AgeLabel",
        y="Enrollments",
        text="Enrollments",
        title="Unique Enrollments by Learner Age",
        labels={
            "AgeLabel": "Learner Age (years)",
            "Enrollments": "Number of Enrollments"
        }
    )
    age_enrollment_chart.update_traces(textposition="outside")
    age_enrollment_chart.update_layout(
        xaxis=dict(
            type="category",
            categoryorder="array",
            categoryarray=age_enrollment_data["AgeLabel"].tolist()
        ),
        yaxis=dict(rangemode="tozero"),
        bargap=0.18
    )
    st.plotly_chart(
        age_enrollment_chart,
        use_container_width=True
    )
else:
    st.info("No enrollment records are available for the selected filters.")

# --------------------------------
# 11. GENDER PARTICIPATION
# --------------------------------

st.subheader("Gender Participation")

gender_data = (
    learner_data.groupby("Gender")["UserID"]
    .nunique()
    .reset_index(name="Learners")
)

if not gender_data.empty:

    gender_data["Percentage"] = (
        gender_data["Learners"] /
        gender_data["Learners"].sum() * 100
    ).round(2)

    gender_chart = px.pie(
        gender_data,
        names="Gender",
        values="Learners",
        hole=0.45,
        title="Gender Participation Ratio",
        hover_data=["Percentage"]
    )

    st.plotly_chart(
        gender_chart,
        use_container_width=True
    )

    st.dataframe(
        gender_data,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No gender data available.")

# --------------------------------
# 12. GENDER-BASED COURSE PREFERENCES
# --------------------------------

st.subheader("Course Preferences by Gender")

preference_dimensions = [
    ("CourseCategory", "Course Category"),
    ("CourseLevel", "Course Level"),
    ("CourseType", "Course Type")
]
preference_tabs = st.tabs([label for _, label in preference_dimensions])

for preference_tab, (dimension, dimension_label) in zip(
    preference_tabs,
    preference_dimensions
):
    with preference_tab:
        preference_data = (
            filtered_df.groupby(["Gender", dimension])["TransactionID"]
            .nunique()
            .reset_index(name="Enrollments")
        )

        if not preference_data.empty:
            preference_data["GenderEnrollments"] = (
                preference_data.groupby("Gender")["Enrollments"]
                .transform("sum")
            )
            preference_data["PreferenceShare"] = (
                preference_data["Enrollments"]
                / preference_data["GenderEnrollments"] * 100
            )

            preference_chart = px.bar(
                preference_data,
                x=dimension,
                y="PreferenceShare",
                color="Gender",
                barmode="group",
                title=f"Enrollment Preference by Gender and {dimension_label}",
                hover_data={
                    "Enrollments": True,
                    "PreferenceShare": ":.1f",
                    "GenderEnrollments": False
                },
                labels={
                    dimension: dimension_label,
                    "PreferenceShare": "Share of Gender's Enrollments (%)",
                    "Gender": "Gender"
                }
            )
            preference_chart.update_layout(
                yaxis=dict(rangemode="tozero", ticksuffix="%"),
                xaxis_tickangle=-30
            )
            st.plotly_chart(
                preference_chart,
                use_container_width=True
            )
        else:
            st.info("No course preference records match the selected filters.")

# --------------------------------
# 13. QUICK CATEGORY OVERVIEW
# --------------------------------

st.subheader("Course Category Overview")

category_data = (
    filtered_df.groupby("CourseCategory")["TransactionID"]
    .nunique()
    .reset_index(name="Enrollments")
    .sort_values("Enrollments", ascending=False)
)

if not category_data.empty:
    fig = px.bar(
        category_data,
        x="CourseCategory",
        y="Enrollments",
        title="Enrollments by Course Category",
        text="Enrollments"
    )

    fig.update_layout(
        xaxis_title="Course Category",
        yaxis_title="Total Enrollments",
        xaxis_tickangle=-35
    )

    st.plotly_chart(fig, use_container_width=True)

    # Show the most and least enrolled categories, including ties.
    most_enrollments = category_data["Enrollments"].max()
    least_enrollments = category_data["Enrollments"].min()

    most_popular = ", ".join(
        category_data.loc[
            category_data["Enrollments"] == most_enrollments,
            "CourseCategory"
        ].astype(str)
    )
    least_popular = ", ".join(
        category_data.loc[
            category_data["Enrollments"] == least_enrollments,
            "CourseCategory"
        ].astype(str)
    )

    popular_col, least_popular_col = st.columns(2)
    popular_col.metric(
        "Most Popular Course Category",
        most_popular,
        f"{most_enrollments:,} enrollments",
        delta_color="off"
    )
    least_popular_col.metric(
        "Least Popular Course Category",
        least_popular,
        f"{least_enrollments:,} enrollments",
        delta_color="off"
    )
else:
    st.info("No records match the selected filters.")

# --------------------------------
# 14. DATA PREVIEW
# --------------------------------

with st.expander("View filtered dataset"):
    # Do not display names or email addresses
    display_columns = [
        col for col in filtered_df.columns
        if col not in ["UserName", "Email"]
    ]

    st.dataframe(
        filtered_df[display_columns].head(100),
        use_container_width=True
    )

st.caption(
    "EduPro Learner Intelligence Project | "
    "Descriptive Analytics"
)
