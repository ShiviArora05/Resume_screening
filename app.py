import streamlit as st
import pandas as pd
import plotly.express as px
import os
import tempfile
from datetime import datetime

# Import custom modules
import database as db
import extractor as ext
import analyzer as alz
import email_sender as ems

# Page config & Title
st.set_page_config(
    page_title="Resume Screening System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Database
db.init_db()

# ----------------- SESSION STATE STATE MANAGERS -----------------
# Ensure input fields start completely blank every time the user opens the app fresh
if 'job_title_key' not in st.session_state:
    st.session_state['job_title_key'] = ""
if 'job_desc_key' not in st.session_state:
    st.session_state['job_desc_key'] = ""

# Track the active job ID for the current session
if 'active_job_id' not in st.session_state:
    # Look up the most recently screened job description in the database, if any exist
    jobs = db.get_job_descriptions()
    if jobs:
        st.session_state['active_job_id'] = jobs[0]['id']
    else:
        st.session_state['active_job_id'] = None

active_job_id = st.session_state['active_job_id']

# ----------------- SIDEBAR CONFIG & THEME TOGGLE -----------------
with st.sidebar:
    st.markdown('<h1 class="gradient-text" style="font-size: 1.8rem; margin-bottom: 20px;">Resume Screener</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Dynamic theme selector
    light_mode = st.toggle("🌓 Light Mode Theme", value=False)
    
    st.markdown("---")
    
    # Navigation Menu
    page = st.radio(
        "🎛️ Navigation Menu",
        ["🔍 Screen Resumes", "📊 Dashboard", "🔎 Search & Filter", "✉️ Candidate Outreach"]
    )
    
    st.markdown("---")
    
    # Option to clear the screening database
    if st.button("🗑️ Clear Screened Candidates", use_container_width=True):
        if active_job_id:
            db.clear_job_candidates(active_job_id)
            db.delete_job_description(active_job_id)
        st.session_state['active_job_id'] = None
        st.session_state['job_title_key'] = ""
        st.session_state['job_desc_key'] = ""
        st.success("All candidate records and job details cleared!")
        st.rerun()
        
    st.markdown("---")
    st.markdown("<small style='color: #64748b;'>Developed by Shivi Arora<br>© 2026 Resume Screening System</small>", unsafe_allow_html=True)

# ----------------- PYTHON SIDE THEME VARIABLES -----------------
text_color = "#0f172a" if light_mode else "#f8fafc"
muted_color = "#475569" if light_mode else "#94a3b8"
card_bg = "#ffffff" if light_mode else "#1e293b"
card_bg_hover = "#f8fafc" if light_mode else "#334155"
card_border = "#cbd5e1" if light_mode else "#334155"

# ----------------- SINGLE INTEGRATED CUSTOM CSS BLOCK -----------------
# Dynamically styles all HTML widgets, layouts, and overrides Streamlit's menus.
css_style = ""
if light_mode:
    # --- LIGHT MODE THEME CSS ---
    chart_template = "plotly_white"
    css_style = """
    /* Hide Streamlit header, deploy button, and main menu */
    header {visibility: hidden !important; height: 0px !important;}
    [data-testid="stHeader"] {display: none !important;}
    footer {visibility: hidden !important;}

    /* Primary App Container */
    .stApp {
        background-color: #f8fafc !important;
        color: #0f172a !important;
    }
    
    /* Main Heading */
    h1, h2, h3, h4, h5, h6, p, label, li, span, small {
        color: #0f172a !important;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #f1f5f9 !important;
        border-right: 1px solid #cbd5e1 !important;
    }
    [data-testid="stSidebar"] * {
        color: #0f172a !important;
    }
    
    /* Gradient headers override */
    .gradient-text {
        background: linear-gradient(135deg, #4f46e5 0%, #6366f1 100%) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
    }
    
    /* Premium metric card container */
    .metric-card {
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03) !important;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        border-color: #4f46e5 !important;
    }
    
    /* Subheading style */
    .card-title {
        color: #475569 !important;
        font-size: 0.875rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 8px;
    }
    .card-value {
        color: #0f172a !important;
        font-size: 1.875rem;
        font-weight: 700;
    }
    
    /* Result card */
    .candidate-result-card {
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        border-left: 6px solid #4f46e5 !important;
        border-radius: 8px;
        padding: 20px;
        margin-bottom: 16px;
    }
    
    /* Custom Badges */
    .badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-right: 6px;
        margin-bottom: 6px;
    }
    .badge-match {
        background-color: rgba(16, 185, 129, 0.15) !important;
        color: #047857 !important;
        border: 1px solid rgba(16, 185, 129, 0.4) !important;
    }
    .badge-missing {
        background-color: rgba(245, 158, 11, 0.15) !important;
        color: #b45309 !important;
        border: 1px solid rgba(245, 158, 11, 0.4) !important;
    }
    .badge-info {
        background-color: rgba(99, 102, 241, 0.15) !important;
        color: #4338ca !important;
        border: 1px solid rgba(99, 102, 241, 0.4) !important;
    }
    
    /* Forms, inputs, boxes styling in Light Mode */
    div[data-baseweb="input"] input, div[data-baseweb="textarea"] textarea {
        color: #0f172a !important;
        background-color: #ffffff !important;
    }
    .stExpander {
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 8px;
    }
    """
else:
    # --- DARK MODE THEME CSS ---
    chart_template = "plotly_dark"
    css_style = """
    /* Hide Streamlit header, deploy button, and main menu */
    header {visibility: hidden !important; height: 0px !important;}
    [data-testid="stHeader"] {display: none !important;}
    footer {visibility: hidden !important;}

    /* Primary App Container */
    .stApp {
        background-color: #0f172a !important;
        color: #f8fafc !important;
    }
    
    /* Heading elements */
    h1, h2, h3, h4, h5, h6, p, label, li, span, small {
        color: #f8fafc !important;
    }
    
    /* Sidebar container styling */
    [data-testid="stSidebar"] {
        background-color: #1e293b !important;
        border-right: 1px solid #334155 !important;
    }
    [data-testid="stSidebar"] * {
        color: #f8fafc !important;
    }
    
    /* Gradient headers */
    .gradient-text {
        background: linear-gradient(135deg, #a5b4fc 0%, #6366f1 100%) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        font-weight: 800;
    }
    
    /* Premium metric card container */
    .metric-card {
        background-color: #1e293b !important;
        border: 1px solid #334155 !important;
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06) !important;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        border-color: #6366f1 !important;
    }
    
    /* Subheading style */
    .card-title {
        color: #94a3b8 !important;
        font-size: 0.875rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 8px;
    }
    .card-value {
        color: #f8fafc !important;
        font-size: 1.875rem;
        font-weight: 700;
    }
    
    /* Result card */
    .candidate-result-card {
        background-color: #1e293b !important;
        border: 1px solid #334155 !important;
        border-left: 6px solid #6366f1 !important;
        border-radius: 8px;
        padding: 20px;
        margin-bottom: 16px;
    }
    
    /* Custom Badges */
    .badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-right: 6px;
        margin-bottom: 6px;
    }
    .badge-match {
        background-color: rgba(16, 185, 129, 0.15) !important;
        color: #10b981 !important;
        border: 1px solid rgba(16, 185, 129, 0.3) !important;
    }
    .badge-missing {
        background-color: rgba(245, 158, 11, 0.15) !important;
        color: #f59e0b !important;
        border: 1px solid rgba(245, 158, 11, 0.3) !important;
    }
    .badge-info {
        background-color: rgba(99, 102, 241, 0.15) !important;
        color: #6366f1 !important;
        border: 1px solid rgba(99, 102, 241, 0.3) !important;
    }
    
    /* Input formatting Dark Mode */
    div[data-baseweb="input"] input, div[data-baseweb="textarea"] textarea {
        color: #f8fafc !important;
        background-color: #1e293b !important;
    }
    .stExpander {
        background-color: #1e293b !important;
        border: 1px solid #334155 !important;
    }
    """

st.markdown(f"<style>{css_style}</style>", unsafe_allow_html=True)

# ----------------- PAGE 1: UPLOAD & SCREEN (DEFAULT LANDING PAGE) -----------------
if page == "🔍 Screen Resumes":
    st.markdown('<h1 class="gradient-text">Resume Screening System</h1>', unsafe_allow_html=True)
    st.markdown("Paste your Job Description, upload candidate resumes, and analyze match scores immediately.")
    st.markdown("---")
    
    st.markdown("### 📋 Step 1: Input Job Details")
    
    # Standard text boxes. Will start completely blank when session starts.
    job_title_input = st.text_input(
        "Job Profile Title",
        key="job_title_key",
        placeholder="e.g. Senior Python Developer"
    )
    
    job_desc_input = st.text_area(
        "Job Description / Required Skills",
        key="job_desc_key",
        height=200,
        placeholder="Paste your job description text here..."
    )
    
    st.markdown("### 📤 Step 2: Upload Resumes")
    uploaded_files = st.file_uploader(
        "Select candidate resumes in PDF or TXT formats (multiple files supported)",
        type=["pdf", "txt"],
        accept_multiple_files=True
    )
    
    if uploaded_files:
        if st.button("⚡ Process & Analyze Resumes", type="primary"):
            if not job_title_input or not job_desc_input:
                st.error("Please enter both Job Title and Job Description before processing!")
            else:
                progress_bar = st.progress(0.0)
                status_text = st.empty()
                
                # Check if we should reuse the current active job ID
                reuse_job = False
                if active_job_id:
                    existing_job = db.get_job_description_by_id(active_job_id)
                    if existing_job and existing_job['title'] == job_title_input and existing_job['description'] == job_desc_input:
                        reuse_job = True
                
                if reuse_job:
                    target_job_id = active_job_id
                else:
                    # Create a new job description in SQLite since the details differ
                    extracted_skills = alz.extract_skills_from_text(job_desc_input)
                    skills_str = ", ".join(sorted(list(extracted_skills)))
                    target_job_id = db.add_job_description(job_title_input, job_desc_input, skills_str)
                    st.session_state['active_job_id'] = target_job_id
                    active_job_id = target_job_id
                
                # Fetch skills from current active job to run matches
                job_ref = db.get_job_description_by_id(target_job_id)
                jd_skills = [s.strip() for s in job_ref['skills'].split(",") if s.strip()]
                
                # Process uploads
                with tempfile.TemporaryDirectory() as temp_dir:
                    processed_count = 0
                    total_files = len(uploaded_files)
                    
                    for idx, file in enumerate(uploaded_files):
                        status_text.text(f"Extracting text from {file.name}...")
                        
                        # Save to temp file
                        temp_filepath = os.path.join(temp_dir, file.name)
                        with open(temp_filepath, "wb") as f:
                            f.write(file.getvalue())
                            
                        # Extract contents
                        extracted = ext.extract_resume_info(temp_filepath)
                        
                        if extracted:
                            status_text.text(f"Scoring {extracted['name']} against job requirements...")
                            
                            # Match resume text
                            scores = alz.score_resume(
                                extracted['text'], 
                                job_desc_input,
                                job_skills_input=jd_skills if jd_skills else None
                            )
                            
                            # Save to database
                            db.add_candidate(
                                job_id=target_job_id,
                                name=extracted['name'],
                                email=extracted['email'],
                                phone=extracted['phone'],
                                filename=extracted['filename'],
                                resume_text=extracted['text'],
                                extracted_skills=scores['extracted_resume_skills'],
                                overall_score=scores['overall_score'],
                                cosine_score=scores['cosine_score'],
                                skill_score=scores['skill_score'],
                                matched_skills=scores['matched_skills'],
                                missing_skills=scores['missing_skills']
                            )
                            processed_count += 1
                            
                        progress_bar.progress((idx + 1) / total_files)
                        
                    status_text.empty()
                    progress_bar.empty()
                    st.success(f"Successfully screened {processed_count} of {total_files} resumes!")
                    
                # Reload to show fresh results
                st.rerun()
                
    # Display the results of screening below
    st.markdown("---")
    st.markdown("### 🔍 Current Screening Results")
    
    if not active_job_id:
        st.info("No candidates screened yet. Fill out the job details, upload resumes, and click 'Process & Analyze Resumes'.")
    else:
        candidates = db.get_candidates(active_job_id)
        if not candidates:
            st.info("No candidates screened yet for this profile.")
        else:
            for cand in candidates:
                score = cand['overall_score']
                if score >= 75.0:
                    score_color = "#10b981"  # Green
                elif score >= 50.0:
                    score_color = "#f59e0b"  # Orange
                else:
                    score_color = "#ef4444"  # Red
                    
                with st.container():
                    st.markdown(f"""
                    <div class="candidate-result-card" style="background-color: {card_bg}; border: 1px solid {card_border}; border-left: 6px solid #6366f1;">
                        <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 8px;">
                            <div>
                                <h3 style="margin: 0; color: {text_color};">{cand['name']}</h3>
                                <small style="color: {muted_color};">Filename: {cand['filename']} | Screened: {datetime.strptime(cand['applied_at'], '%Y-%m-%d %H:%M:%S').strftime('%b %d, %Y')}</small>
                            </div>
                            <div style="text-align: right;">
                                <span style="font-size: 1.5rem; font-weight: 700; color: {score_color};">{score}%</span>
                                <div style="font-size: 0.75rem; color: {muted_color};">Match Score</div>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    # Show contacts inline
                    c_details = []
                    if cand['email']:
                        c_details.append(f"📧 **Email:** {cand['email']}")
                    if cand['phone']:
                        c_details.append(f"📞 **Phone:** {cand['phone']}")
                    st.markdown(" | ".join(c_details) if c_details else "⚠️ No contact details extracted.")
                    
                    # Display individual score weights
                    st.markdown(f"**Semantic Similarity Score:** `{cand['cosine_score']}%` | **Keywords/Skills Match:** `{cand['skill_score']}%` ")
                    
                    # Render matched and missing skills as badges
                    st.markdown("**Matched Skills:**")
                    matched_html = ""
                    for s in cand['matched_skills']:
                        matched_html += f"<span class='badge badge-match'>{s}</span>"
                    if matched_html:
                        st.markdown(matched_html, unsafe_allow_html=True)
                    else:
                        st.markdown("*None matching.*")
                        
                    st.markdown("**Missing Skills:**")
                    missing_html = ""
                    for s in cand['missing_skills']:
                        missing_html += f"<span class='badge badge-missing'>{s}</span>"
                    if missing_html:
                        st.markdown(missing_html, unsafe_allow_html=True)
                    else:
                        st.markdown("*None missing.*")
                    
                    # Inline Recruiter Notes & Shortlist toggle
                    note_col, sl_col = st.columns([3, 1])
                    
                    with note_col:
                        notes_input = st.text_input(
                            "Recruiter Notes",
                            value=cand['notes'] or "",
                            key=f"note_input_{cand['id']}",
                            placeholder="Add candidate notes (e.g. 'Highly experienced', 'Missing Docker')"
                        )
                        if cand['notes'] != notes_input:
                            db.update_candidate_notes(cand['id'], notes_input)
                            st.toast(f"Saved notes for {cand['name']}")
                            
                    with sl_col:
                        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
                        shortlisted_state = cand['shortlisted'] == 1
                        sl_chk = st.checkbox(
                            "Shortlist Candidate",
                            value=shortlisted_state,
                            key=f"sl_chk_{cand['id']}"
                        )
                        if sl_chk != shortlisted_state:
                            db.update_shortlist_status(cand['id'], sl_chk)
                            st.toast(f"Candidate {cand['name']} {'shortlisted!' if sl_chk else 'removed from shortlist.'}")
                            st.rerun()
                            
                    st.markdown("</div>", unsafe_allow_html=True)


# ----------------- PAGE 2: DASHBOARD -----------------
elif page == "📊 Dashboard":
    st.markdown('<h1 class="gradient-text">Screening Dashboard</h1>', unsafe_allow_html=True)
    
    if not active_job_id:
        st.info("No active screening records. Please go to the 'Screen Resumes' tab, add job details and run the screener first.")
    else:
        job_details = db.get_job_description_by_id(active_job_id)
        st.markdown(f"Screening analytics for job profile: **{job_details['title'] if job_details and job_details['title'] else 'Unnamed Job Profile'}**")
        st.markdown("---")
        
        stats = db.get_dashboard_stats(active_job_id)
        
        # 4 Metric Cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card" style="background-color: {card_bg}; border: 1px solid {card_border};">
                <div class="card-title" style="color: {muted_color};">Total Resumes Screened</div>
                <div class="card-value" style="color: {text_color};">{stats['total_resumes']}</div>
            </div>
            """, unsafe_allow_html=True)
            
        with col2:
            st.markdown(f"""
            <div class="metric-card" style="background-color: {card_bg}; border: 1px solid {card_border};">
                <div class="card-title" style="color: {muted_color};">Shortlisted Candidates</div>
                <div class="card-value" style="color: #10b981;">{stats['shortlisted']}</div>
            </div>
            """, unsafe_allow_html=True)
            
        with col3:
            st.markdown(f"""
            <div class="metric-card" style="background-color: {card_bg}; border: 1px solid {card_border};">
                <div class="card-title" style="color: {muted_color};">Average Match Score</div>
                <div class="card-value" style="color: #6366f1;">{stats['avg_score']}%</div>
            </div>
            """, unsafe_allow_html=True)
            
        with col4:
            st.markdown(f"""
            <div class="metric-card" style="background-color: {card_bg}; border: 1px solid {card_border};">
                <div class="card-title" style="color: {muted_color};">Top Candidate</div>
                <div class="card-value" style="font-size: 1.15rem; color: #a5b4fc; margin-top: 10px;">{stats['top_candidate']}</div>
            </div>
            """, unsafe_allow_html=True)
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Load candidate lists for visualizations
        candidates = db.get_candidates(active_job_id)
        
        if len(candidates) == 0:
            st.info("No candidates screened yet. Go to the 'Screen Resumes' page to run an analysis first!")
        else:
            # Grid layout for charts
            chart_col1, chart_col2 = st.columns(2)
            df_candidates = pd.DataFrame(candidates)
            
            with chart_col1:
                st.markdown("### Match Scores Distribution")
                fig = px.histogram(
                    df_candidates, 
                    x="overall_score", 
                    nbins=10, 
                    labels={"overall_score": "Score (%)"},
                    color_discrete_sequence=["#6366f1"],
                    template=chart_template
                )
                fig.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                    margin=dict(l=20, r=20, t=30, b=20),
                    xaxis=dict(showgrid=False),
                    yaxis=dict(showgrid=True)
                )
                st.plotly_chart(fig, use_container_width=True)
                
            with chart_col2:
                st.markdown("### Top Skills Among Candidates")
                all_skills = []
                for cand in candidates:
                    all_skills.extend(cand['extracted_skills'])
                
                if all_skills:
                    skill_counts = pd.Series(all_skills).value_counts().reset_index()
                    skill_counts.columns = ['Skill', 'Count']
                    
                    fig_skills = px.bar(
                        skill_counts.head(10),
                        y="Skill",
                        x="Count",
                        orientation='h',
                        color="Count",
                        color_continuous_scale="Viridis",
                        template=chart_template
                )
                    fig_skills.update_layout(
                        plot_bgcolor="rgba(0,0,0,0)",
                        paper_bgcolor="rgba(0,0,0,0)",
                        margin=dict(l=20, r=20, t=30, b=20),
                        xaxis=dict(showgrid=True),
                        yaxis=dict(showgrid=False, categoryorder='total ascending'),
                        coloraxis_showscale=False
                    )
                    st.plotly_chart(fig_skills, use_container_width=True)
                else:
                    st.info("No skills could be extracted from resumes yet.")
                    
            # Leaderboard with interactive Data Editor
            st.markdown("### 🏆 Candidate Leaderboard")
            
            leaderboard_data = []
            for i, c in enumerate(candidates):
                leaderboard_data.append({
                    "Rank": i + 1,
                    "ID": c["id"],
                    "Name": c["name"],
                    "Email": c["email"] or "N/A",
                    "Phone": c["phone"] or "N/A",
                    "Score (%)": c["overall_score"],
                    "Shortlisted": c["shortlisted"] == 1
                })
                
            df_leaderboard = pd.DataFrame(leaderboard_data)
            
            edited_df = st.data_editor(
                df_leaderboard,
                column_config={
                    "Rank": st.column_config.NumberColumn(width=60),
                    "ID": st.column_config.NumberColumn(disabled=True, width=60),
                    "Name": st.column_config.TextColumn(disabled=True),
                    "Email": st.column_config.TextColumn(disabled=True),
                    "Phone": st.column_config.TextColumn(disabled=True),
                    "Score (%)": st.column_config.ProgressColumn(
                        format="%.1f%%",
                        min_value=0.0,
                        max_value=100.0
                    ),
                    "Shortlisted": st.column_config.CheckboxColumn(
                        help="Toggle shortlist status for this candidate"
                    )
                },
                hide_index=True,
                width="stretch"
            )
            
            if not edited_df.equals(df_leaderboard):
                for index, row in edited_df.iterrows():
                    old_row = df_leaderboard.iloc[index]
                    if row["Shortlisted"] != old_row["Shortlisted"]:
                        db.update_shortlist_status(int(row["ID"]), row["Shortlisted"])
                st.success("Shortlist statuses updated successfully!")
                st.rerun()


# ----------------- PAGE 3: SEARCH & FILTER -----------------
elif page == "🔎 Search & Filter":
    st.markdown('<h1 class="gradient-text">Search & Filter</h1>', unsafe_allow_html=True)
    
    if not active_job_id:
        st.info("No active screening records. Please go to the 'Screen Resumes' tab, add job details and run the screener first.")
    else:
        job_details = db.get_job_description_by_id(active_job_id)
        st.markdown(f"Search and filter candidate profiles for **{job_details['title'] if job_details and job_details['title'] else 'Unnamed Job Profile'}**.")
        st.markdown("---")
        
        ctrl_col1, ctrl_col2, ctrl_col3 = st.columns([2, 2, 1])
        
        with ctrl_col1:
            search_query = st.text_input("🔍 Search candidates by name or skills", placeholder="e.g. John, Python, SQL")
            
        with ctrl_col2:
            score_range = st.slider("📊 Minimum Match Score (%)", min_value=0, max_value=100, value=40)
            
        with ctrl_col3:
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            shortlisted_only = st.checkbox("✅ Shortlisted Only", value=False)
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Query database with filters
        filtered_candidates = db.get_candidates(
            job_id=active_job_id,
            min_score=float(score_range),
            search_query=search_query if search_query else None,
            shortlisted_only=shortlisted_only
        )
        
        if not filtered_candidates:
            st.warning("No candidates found matching the selected filters.")
        else:
            st.write(f"Showing **{len(filtered_candidates)}** candidates matching criteria:")
            
            # Prepare export dataframe
            export_rows = []
            for c in filtered_candidates:
                export_rows.append({
                    "Name": c['name'],
                    "Email": c['email'] or "N/A",
                    "Phone": c['phone'] or "N/A",
                    "Overall Score (%)": c['overall_score'],
                    "Cosine Score (%)": c['cosine_score'],
                    "Skill Score (%)": c['skill_score'],
                    "Matched Skills": ", ".join(c['matched_skills']),
                    "Missing Skills": ", ".join(c['missing_skills']),
                    "Shortlisted": "Yes" if c['shortlisted'] == 1 else "No",
                    "Notes": c['notes'] or ""
                })
            df_export = pd.DataFrame(export_rows)
            
            # CSV Export Button
            csv_data = df_export.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Export Filtered Candidates to CSV",
                data=csv_data,
                file_name=f"candidates_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Display candidates in a clean, scrollable table view
            st.dataframe(
                df_export,
                column_config={
                    "Overall Score (%)": st.column_config.ProgressColumn(
                        format="%.1f%%",
                        min_value=0.0,
                        max_value=100.0
                    )
                },
                hide_index=True,
                width="stretch"
            )


# ----------------- PAGE 4: CANDIDATE OUTREACH -----------------
elif page == "✉️ Candidate Outreach":
    st.markdown('<h1 class="gradient-text">Candidate Outreach</h1>', unsafe_allow_html=True)
    st.markdown("Send email alerts and notifications to shortlisted candidates.")
    st.markdown("---")
    
    if not active_job_id:
        st.info("No active screening records. Please go to the 'Screen Resumes' tab, add job details and run the screener first.")
    else:
        job_details = db.get_job_description_by_id(active_job_id)
        conf_tab, compose_tab = st.tabs(["⚙️ SMTP Server Configurations", "📝 Compose Email Notification"])
        
        with conf_tab:
            st.markdown("### SMTP Authentication Setup")
            st.info("Set up your custom SMTP credentials to send notifications. Standard integrations include Gmail, Outlook, or SMTP relays.")
            
            smtp_col1, smtp_col2 = st.columns(2)
            with smtp_col1:
                smtp_server = st.text_input("SMTP Server Host", value=st.session_state.get('smtp_server', "smtp.gmail.com"))
                smtp_port = st.number_input("SMTP Server Port", value=st.session_state.get('smtp_port', 465), step=1)
                use_ssl = st.checkbox("Use SSL Connection (Port 465 default)", value=st.session_state.get('use_ssl', True))
                
            with smtp_col2:
                sender_email = st.text_input("Sender Email Address", value=st.session_state.get('sender_email', ""), placeholder="your.email@example.com")
                sender_password = st.text_input("Sender App Password", value=st.session_state.get('sender_password', ""), type="password", placeholder="Enter SMTP authorization token")
                
            # Save credentials in session state
            if st.button("Save SMTP Configurations"):
                st.session_state['smtp_server'] = smtp_server
                st.session_state['smtp_port'] = smtp_port
                st.session_state['use_ssl'] = use_ssl
                st.session_state['sender_email'] = sender_email
                st.session_state['sender_password'] = sender_password
                st.success("SMTP Server configuration updated for this session!")
                
        with compose_tab:
            st.markdown("### Email Template Details")
            st.markdown("Use template variables to dynamically customize the email content: `{name}`, `{score}`, `{job_title}`.")
            
            subject_template = st.text_input(
                "Email Subject Pattern", 
                value=st.session_state.get('subj_temp', "Application Update: Resume Screen Results for {name}")
            )
            
            body_template = st.text_area(
                "Email Message Body Pattern",
                value=st.session_state.get('body_temp', """Dear {name},

Thank you for your application for the {job_title} role. 

We have completed the initial automated screening phase. Your resume was scored at {score}% compatibility matching against our core skills profiles. 

We are pleased to inform you that you have been shortlisted for the next technical evaluation step. Our recruitment specialist will contact you soon.

Best regards,
Hiring Team"""),
                height=250
            )
            
            # Save patterns in session state
            if st.button("Save Email Template"):
                st.session_state['subj_temp'] = subject_template
                st.session_state['body_temp'] = body_template
                st.success("Notification template cached successfully!")

        # Shortlisted outreach recipient table
        st.markdown("---")
        st.markdown("### 👥 Select Shortlisted Recipients")
        
        shortlisted_candidates = db.get_candidates(active_job_id, shortlisted_only=True)
        
        if not shortlisted_candidates:
            st.warning("No candidates have been shortlisted yet. Go to the Dashboard or Search & Filter tab to shortlist candidates first!")
        else:
            st.write(f"Found **{len(shortlisted_candidates)}** shortlisted candidates for outreach.")
            
            # Selection checklist
            recipient_select_all = st.checkbox("Toggle Select All Candidates", value=True)
            
            recipient_list = []
            for cand in shortlisted_candidates:
                col_sel, col_info = st.columns([1, 19])
                with col_sel:
                    selected = st.checkbox(
                        "Select Candidate",
                        value=recipient_select_all,
                        key=f"send_mail_chk_{cand['id']}",
                        label_visibility="collapsed"
                    )
                with col_info:
                    st.markdown(f"**{cand['name']}** ({cand['email'] or 'No Email'}) | Score: `{cand['overall_score']}%` | Applied: `{cand['filename']}`")
                    
                if selected and cand['email']:
                    recipient_list.append(cand)
                    
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Trigger sending notifications
            if st.button("🚀 Dispatch Notification Emails", type="primary", disabled=len(recipient_list) == 0):
                host = st.session_state.get('smtp_server', '')
                port = st.session_state.get('smtp_port', 465)
                ssl_opt = st.session_state.get('use_ssl', True)
                sender = st.session_state.get('sender_email', '')
                pw = st.session_state.get('sender_password', '')
                
                if not host or not sender:
                    st.error("Please configure your SMTP Server Host and Sender Email in the configuration tab first!")
                else:
                    progress_bar = st.progress(0.0)
                    status = st.empty()
                    
                    success_count = 0
                    total_recipients = len(recipient_list)
                    
                    for idx, recipient in enumerate(recipient_list):
                        status.text(f"Preparing message for {recipient['name']}...")
                        
                        subject = subject_template.format(
                            name=recipient['name'], 
                            score=recipient['overall_score'], 
                            job_title=job_details['title'] if job_details and job_details['title'] else "Open Position"
                        )
                        body = body_template.format(
                            name=recipient['name'],
                            score=recipient['overall_score'],
                            job_title=job_details['title'] if job_details and job_details['title'] else "Open Position"
                        )
                        
                        status.text(f"Sending email connection to {recipient['email']}...")
                        
                        success, msg = ems.send_outreach_email(
                            smtp_server=host,
                            smtp_port=port,
                            sender_email=sender,
                            sender_password=pw,
                            recipient_email=recipient['email'],
                            subject=subject,
                            body_content=body,
                            use_ssl=ssl_opt
                        )
                        
                        if success:
                            success_count += 1
                            st.toast(f"Email successfully sent to {recipient['name']}!")
                        else:
                            st.error(f"Failed to send email to {recipient['name']}: {msg}")
                            
                        progress_bar.progress((idx + 1) / total_recipients)
                        
                    status.empty()
                    progress_bar.empty()
                    st.success(f"Outreach complete! Dispatched {success_count} of {total_recipients} emails successfully.")
