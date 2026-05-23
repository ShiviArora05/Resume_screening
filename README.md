# AI Resume Screening System 🤖📄

A professional, feature-rich Applicant Tracking System (ATS) built in Python using **Streamlit** for the frontend and **SQLite** for candidate and analysis persistence. This application allows recruiters to set up multiple job profiles, upload candidate resumes (PDF/TXT), analyze match compatibility using TF-IDF cosine similarity, filter profiles by specific skills, and send email notifications directly to shortlisted candidates.

---

## 🚀 Key Features

### Core Features
- **Multi-Project Job Management:** Setup and swap between multiple job listings, each with its own job description.
- **Resume Parsing & Information Extraction:** Supports uploading multiple resumes in `.pdf` and `.txt` formats. Automatically extracts:
  - Candidate Name (via heuristics and filename cleaning)
  - Contact Details (Email address and Phone number using regex)
  - Raw resume text
- **NLP Match Engine:** Calculates two separate compatibility scores:
  - **Core Skills Match (60% weight):** Percentage of job description skills matched in the candidate's profile.
  - **Semantic Context Score (40% weight):** Vector cosine similarity score computed using TF-IDF.
- **Recruiter Dashboard:**
  - Dynamic metrics cards showing Total Resumes, Shortlisted Candidates, Average Match Score, and Top Candidate.
  - Interactive charts (Score distribution histogram and Top 10 candidate skills bar chart).
  - Leaderboard data editor allowing immediate in-line toggling of the shortlisting state.
- **Advanced Search & Filtering:**
  - Real-time text search covering candidate names and skills.
  - Minimum match score range filtering.
  - One-click CSV export of filtered candidates with emails, scores, matching/missing skills, and recruiter notes.

### Done Bonus Features
- **Automatic Skill Extraction:** Automatically matches candidate texts against a dictionary of 500+ technology, dev, cloud, database, and soft skills.
- **Ranked Leaderboard:** Ranks candidates dynamically based on their weighted match percentages.
- **Email Notification System:** Fully-fledged SMTP outreach configuration tab with template supports (e.g. `{name}`, `{score}`) to contact shortlisted candidates in batches.
- **Premium Dark Mode Aesthetic:** Modern, elegant Slate-900 look-and-feel using custom styling, matching badges, and smooth gradient highlights.

---

## 🛠️ Built With

- **Python 3.14+**
- **Streamlit** (Interactive Frontend UI)
- **Pandas** (Data wrangling & CSV export)
- **Scikit-learn** (TF-IDF vectorizer & Cosine Similarity computation)
- **pypdf** (PDF Text parsing)
- **Plotly** (Dynamic interactive charts)
- **SQLite** (Relational storage & search indexing)
- **ReportLab** (For programmatic sample PDF resume generation)

---

## 📂 Project Architecture

```
Resume_screening/
│
├── .streamlit/
│   └── config.toml         # Custom dark theme and server options
│
├── sample_resumes/         # Generated mock profiles for evaluation
│   ├── Jane_Doe_Python_Developer.pdf
│   ├── John_Smith_Java_Developer.pdf
│   └── Alice_Johnson_Frontend_Developer.txt
│
├── app.py                  # Main entry point (Streamlit UI layout)
├── database.py             # SQLite helper for tables initialization and queries
├── extractor.py            # PDF/TXT parsing and Regex contacts retrieval
├── analyzer.py             # NLP-based scoring engine & Skill dictionary
├── email_sender.py         # SMTP email dispatcher
├── test_resume_screening.py# Automated unittest script for backend systems
├── create_sample_resumes.py# Programmatic generator for the test profiles
└── requirements.txt        # Third-party package requirements list
```

---

## 🏁 Quick Installation Guide

Ensure you have Python 3 installed. Follow these terminal steps:

1. **Clone or download** this project folder to your local directory.
2. **Open your terminal** and navigate into the project directory:
   ```bash
   cd Resume_screening
   ```
3. **Create a virtual environment:**
   ```bash
   python3 -m venv .venv
   ```
4. **Activate the virtual environment:**
   - **On MacOS/Linux:**
     ```bash
     source .venv/bin/activate
     ```
   - **On Windows:**
     ```cmd
     .venv\Scripts\activate
     ```
5. **Install the dependencies:**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

---

## 🏃 Run the Application

### Step 1: Generate Sample Resumes for Testing (Optional)
If you want to immediately load mock candidates to test the matching system, run our automated generation script inside the virtual environment:
```bash
python create_sample_resumes.py
```
This creates a `sample_resumes/` folder containing three distinct candidate profiles matching different skill levels.

### Step 2: Boot the Streamlit Server
Run the application server using:
```bash
streamlit run app.py
```
A browser tab will automatically open at `http://localhost:8501`. If it doesn't open, copy and paste the URL into your browser.

---

## 🧪 Running Automated Tests
Run the backend unit tests to verify database, text parsing, and scoring logic correctness:
```bash
python -m unittest test_resume_screening.py
```
Expected output should finish with:
```
Ran 3 tests in 0.201s
OK
```

---

## 🎯 Application Walkthrough

1. **Setup Job Profile:**
   - On first boot, you can click **"Load Demo Python Developer Profile"** or fill out the form in the sidebar under "Create New Job Project..." to define a custom role.
2. **Screen Candidates:**
   - Go to the **"Upload & Screen Resumes"** page.
   - Click the file uploader and upload the files inside `sample_resumes/` (or upload your own PDF/TXT resumes).
   - Click **"Process & Score Resumes"**. 
   - Scroll down to see candidate cards detailing contact details, matched/missing skill badges, overall match score, and text areas to add custom notes.
3. **Dashboard Insights:**
   - Navigate to the **"Dashboard"** page to view general KPIs (Total profiles, Average compatibility, Leaderboards).
   - Toggle the **"Shortlisted"** checkboxes directly inside the leaderboard table; they will save to the SQLite database automatically.
4. **Search and CSV Export:**
   - Navigate to the **"Search & Filter"** page.
   - Adjust the score slider, search for specific keywords like "Python", and download the matching spreadsheet via the **"Export Filtered Candidates to CSV"** button.
5. **Outreach & Communication:**
   - Navigate to the **"Candidate Outreach"** page.
   - Fill in your SMTP configurations (e.g. Gmail App Password credentials).
   - Customize your email templates.
   - Select the shortlisted candidates and click **"Dispatch Notification Emails"** to send them update alerts!
