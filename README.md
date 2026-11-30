# EduPro Learner Intelligence Dashboard

A Streamlit dashboard for exploring learner demographics, enrollment activity, and course preferences in the EduPro online learning dataset.

## Features

- Learner overview metrics: unique learners, average age, gender categories, enrollments, and courses.
- Learner counts by exact age and age group.
- Enrollment counts by learner age.
- Gender participation and course preference charts for category, level, and course type.
- Enrollment popularity by course category, including the most and least popular categories.
- Filters for age group, gender, course category, and course level.
- CSV upload in the sidebar. Upload one or more datasets and append them to the default data or use the uploads alone for the current session.
- Filtered data preview that omits usernames and email addresses.

## Requirements

- Python 3.10 or newer
- Packages listed in [`requirements.txt`](requirements.txt)

## Run the dashboard

Open a terminal in this folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app1.py
```

Streamlit prints the local address when the app starts. By default, it is <http://localhost:8501>.

For macOS or Linux, create and activate the environment with:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app1.py
```

## Dashboard data

The app loads `EduPro_Integrated.csv` when that local source file is present. In a checkout that does not include the private source file, it falls back to `EduPro_Integrated_Public.csv`. The public fallback has usernames and email addresses removed and replaces original user IDs with random anonymous IDs.

You can add CSV files using **Add dataset CSV file(s)** in the sidebar. Uploaded CSV files must include these columns:

```text
TransactionID, UserID, CourseID, Age, Gender,
CourseCategory, CourseLevel, CourseType
```

`AgeGroup` is created automatically if it is missing. `TransactionDate` is optional. Uploads are held in the active app session and do not overwrite or save into the source CSV.

## Project files

- `app1.py`: Streamlit application.
- `EduPro_Integrated_Public.csv`: sanitized fallback dataset used by the published dashboard.
- `EduPro_Integrated.csv`, user-level source extracts, and `Untitled.ipynb` are local analysis files and are excluded from the GitHub commit because they contain or may display identifying user data.
- Other CSV files: prepared summary outputs for age, gender, course category, course level, and course type.
- `requirements.txt`: Python dependencies for the dashboard and notebook.

## Run the analysis notebook

Install the requirements, then start Jupyter from this folder:

```bash
jupyter notebook Untitled.ipynb
```

The notebook reads the project CSV files by their relative filenames, so keep the data files in this folder.
