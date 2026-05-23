import sqlite3
import json
import os
from datetime import datetime

DB_NAME = "resume_screening.db"

def get_db_connection():
    """Establishes a connection to the SQLite database."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database schema if it doesn't already exist."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create Job Descriptions table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS job_descriptions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        skills TEXT, -- Comma-separated or JSON list of required skills
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Create Candidates table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS candidates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_id INTEGER,
        name TEXT NOT NULL,
        email TEXT,
        phone TEXT,
        filename TEXT,
        resume_text TEXT,
        extracted_skills TEXT, -- JSON array of strings
        overall_score REAL DEFAULT 0.0,
        cosine_score REAL DEFAULT 0.0,
        skill_score REAL DEFAULT 0.0,
        matched_skills TEXT, -- JSON array of strings
        missing_skills TEXT, -- JSON array of strings
        shortlisted INTEGER DEFAULT 0, -- 0 for false, 1 for true
        notes TEXT,
        applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (job_id) REFERENCES job_descriptions (id) ON DELETE CASCADE
    )
    """)
    
    conn.commit()
    conn.close()

def add_job_description(title, description, skills=""):
    """Inserts a new job description and returns its ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO job_descriptions (title, description, skills) VALUES (?, ?, ?)",
        (title, description, skills)
    )
    job_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return job_id

def update_job_description(job_id, title, description, skills=""):
    """Updates an existing job description's title, text and skills list."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE job_descriptions SET title = ?, description = ?, skills = ? WHERE id = ?",
        (title, description, skills, job_id)
    )
    conn.commit()
    conn.close()

def clear_job_candidates(job_id):
    """Deletes all candidates associated with a job description."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM candidates WHERE job_id = ?", (job_id,))
    conn.commit()
    conn.close()


def get_job_descriptions():
    """Retrieves all job descriptions."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM job_descriptions ORDER BY created_at DESC")
    jobs = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jobs

def get_job_description_by_id(job_id):
    """Retrieves a specific job description by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM job_descriptions WHERE id = ?", (job_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def add_candidate(job_id, name, email, phone, filename, resume_text, extracted_skills, 
                  overall_score, cosine_score, skill_score, matched_skills, missing_skills):
    """Inserts a new candidate profile or updates it if the same filename exists for this job."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if candidate filename already exists for this job to avoid duplicate uploads
    cursor.execute(
        "SELECT id FROM candidates WHERE job_id = ? AND filename = ?", 
        (job_id, filename)
    )
    row = cursor.fetchone()
    
    skills_json = json.dumps(extracted_skills)
    matched_json = json.dumps(matched_skills)
    missing_json = json.dumps(missing_skills)
    
    if row:
        candidate_id = row['id']
        cursor.execute("""
            UPDATE candidates 
            SET name = ?, email = ?, phone = ?, resume_text = ?, extracted_skills = ?,
                overall_score = ?, cosine_score = ?, skill_score = ?, 
                matched_skills = ?, missing_skills = ?
            WHERE id = ?
        """, (name, email, phone, resume_text, skills_json, 
              overall_score, cosine_score, skill_score, 
              matched_json, missing_json, candidate_id))
    else:
        cursor.execute("""
            INSERT INTO candidates (
                job_id, name, email, phone, filename, resume_text, extracted_skills,
                overall_score, cosine_score, skill_score, matched_skills, missing_skills
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (job_id, name, email, phone, filename, resume_text, skills_json,
              overall_score, cosine_score, skill_score, matched_json, missing_json))
        candidate_id = cursor.lastrowid
        
    conn.commit()
    conn.close()
    return candidate_id

def get_candidates(job_id=None, min_score=0.0, search_query=None, shortlisted_only=False):
    """Retrieves candidates based on filtering criteria."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM candidates WHERE overall_score >= ?"
    params = [min_score]
    
    if job_id is not None:
        query += " AND job_id = ?"
        params.append(job_id)
        
    if shortlisted_only:
        query += " AND shortlisted = 1"
        
    if search_query:
        query += " AND (name LIKE ? OR extracted_skills LIKE ?)"
        search_param = f"%{search_query}%"
        params.append(search_param)
        params.append(search_param)
        
    query += " ORDER BY overall_score DESC"
    
    cursor.execute(query, params)
    candidates = []
    for row in cursor.fetchall():
        d = dict(row)
        # Parse JSON columns back to Python lists
        d['extracted_skills'] = json.loads(d['extracted_skills']) if d['extracted_skills'] else []
        d['matched_skills'] = json.loads(d['matched_skills']) if d['matched_skills'] else []
        d['missing_skills'] = json.loads(d['missing_skills']) if d['missing_skills'] else []
        candidates.append(d)
        
    conn.close()
    return candidates

def update_shortlist_status(candidate_id, status):
    """Toggles the shortlisting status (1 for shortlisted, 0 for not)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE candidates SET shortlisted = ? WHERE id = ?",
        (1 if status else 0, candidate_id)
    )
    conn.commit()
    conn.close()

def update_candidate_notes(candidate_id, notes):
    """Updates custom recruiter notes for a candidate."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE candidates SET notes = ? WHERE id = ?",
        (notes, candidate_id)
    )
    conn.commit()
    conn.close()

def delete_candidate(candidate_id):
    """Deletes a candidate by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM candidates WHERE id = ?", (candidate_id,))
    conn.commit()
    conn.close()

def delete_job_description(job_id):
    """Deletes a job description and cascades to all its candidates."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM job_descriptions WHERE id = ?", (job_id,))
    cursor.execute("DELETE FROM candidates WHERE job_id = ?", (job_id,))
    conn.commit()
    conn.close()

def get_dashboard_stats(job_id=None):
    """Returns general statistics for the dashboard."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Base queries
    cand_query = "SELECT COUNT(*) FROM candidates"
    short_query = "SELECT COUNT(*) FROM candidates WHERE shortlisted = 1"
    avg_query = "SELECT AVG(overall_score) FROM candidates"
    top_query = "SELECT name, overall_score FROM candidates"
    
    params = []
    if job_id is not None:
        cand_query += " WHERE job_id = ?"
        short_query += " AND job_id = ?"
        avg_query += " WHERE job_id = ?"
        top_query += " WHERE job_id = ?"
        params.append(job_id)
        
    cursor.execute(cand_query, params)
    total_candidates = cursor.fetchone()[0]
    
    cursor.execute(short_query, params)
    shortlisted = cursor.fetchone()[0]
    
    cursor.execute(avg_query, params)
    avg_score = cursor.fetchone()[0] or 0.0
    
    top_query += " ORDER BY overall_score DESC LIMIT 1"
    cursor.execute(top_query, params)
    top_row = cursor.fetchone()
    top_candidate = top_row['name'] if top_row else "N/A"
    top_score = top_row['overall_score'] if top_row else 0.0
    
    conn.close()
    
    return {
        "total_resumes": total_candidates,
        "shortlisted": shortlisted,
        "avg_score": round(avg_score, 1),
        "top_candidate": f"{top_candidate} ({round(top_score, 1)}%)" if top_row else "N/A"
    }
