import os
import unittest
import sqlite3
import json

# Import custom modules to test
import database as db
import extractor as ext
import analyzer as alz

class TestResumeScreeningSystem(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # We will use a mock DB name or temporarily backup and restore the actual one.
        # But to be clean, let's change db.DB_NAME to a test DB name
        db.DB_NAME = "test_resume_screening.db"
        db.init_db()

    @classmethod
    def tearDownClass(cls):
        # Clean up the test database file
        if os.path.exists("test_resume_screening.db"):
            os.remove("test_resume_screening.db")

    def setUp(self):
        # Clean candidate and job description tables before each test
        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM candidates")
        cursor.execute("DELETE FROM job_descriptions")
        conn.commit()
        conn.close()

    def test_database_operations(self):
        # 1. Add Job description
        job_id = db.add_job_description(
            title="Senior QA Engineer",
            description="Looking for an engineer with selenium, pytest, and python.",
            skills="Selenium, Pytest, Python"
        )
        self.assertIsNotNone(job_id)
        
        # Verify it exists
        job = db.get_job_description_by_id(job_id)
        self.assertEqual(job['title'], "Senior QA Engineer")
        self.assertEqual(job['skills'], "Selenium, Pytest, Python")
        
        # 2. Add Candidate
        cand_id = db.add_candidate(
            job_id=job_id,
            name="John Tester",
            email="tester@example.com",
            phone="123-456-7890",
            filename="tester_cv.pdf",
            resume_text="Experienced tester with knowledge of Selenium and Python scripting.",
            extracted_skills=["Python", "Selenium"],
            overall_score=75.0,
            cosine_score=70.0,
            skill_score=80.0,
            matched_skills=["Python", "Selenium"],
            missing_skills=["Pytest"]
        )
        self.assertIsNotNone(cand_id)
        
        # Verify candidate exists and fields are parsed correctly
        candidates = db.get_candidates(job_id=job_id)
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0]['name'], "John Tester")
        self.assertEqual(candidates[0]['email'], "tester@example.com")
        self.assertEqual(candidates[0]['extracted_skills'], ["Python", "Selenium"])
        self.assertEqual(candidates[0]['shortlisted'], 0) # default 0
        
        # Test Shortlisting toggle
        db.update_shortlist_status(cand_id, True)
        candidates = db.get_candidates(job_id=job_id, shortlisted_only=True)
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0]['shortlisted'], 1)
        
        # Test Candidate Notes update
        db.update_candidate_notes(cand_id, "Good candidate, test notes.")
        candidates = db.get_candidates(job_id=job_id)
        self.assertEqual(candidates[0]['notes'], "Good candidate, test notes.")
        
        # Test Stats
        stats = db.get_dashboard_stats(job_id)
        self.assertEqual(stats['total_resumes'], 1)
        self.assertEqual(stats['shortlisted'], 1)
        self.assertEqual(stats['avg_score'], 75.0)

    def test_text_and_entity_extraction(self):
        # 1. Text contact extraction test
        test_text = """
        Johnathan Tester
        Email: test.user@platform.co.uk
        Phone: +91 99999 88888
        
        Profile summary:
        Passionate QA Engineer...
        """
        email, phone = ext.extract_contacts(test_text)
        self.assertEqual(email, "test.user@platform.co.uk")
        self.assertEqual(phone, "+91 99999 88888")
        
        # 2. Candidate Name heuristic tests
        name = ext.extract_candidate_name(test_text, "random_resume.pdf")
        self.assertEqual(name, "Johnathan Tester")
        
        # Test cleaning filename fallback
        name_from_file = ext.extract_candidate_name("Contact info:\nEmail: none@none.com", "John_Doe_CV.pdf")
        self.assertEqual(name_from_file, "John Doe")

    def test_score_and_skills_analysis(self):
        # Define a mock job description
        jd = "Looking for a Software Engineer skilled in Python, Django, and PostgreSQL."
        
        # Resume that matches some criteria
        resume1 = "Software developer. Proficient in Python programming and databases like PostgreSQL."
        scores1 = alz.score_resume(resume1, jd)
        
        # Should detect Python and PostgreSQL as matching skills
        self.assertIn("Python", scores1['matched_skills'])
        self.assertIn("PostgreSQL", scores1['matched_skills'])
        self.assertIn("Django", scores1['missing_skills'])
        self.assertGreater(scores1['overall_score'], 0)
        self.assertGreater(scores1['cosine_score'], 0)
        self.assertGreater(scores1['skill_score'], 0)
        
        # Perfect matching resume (matches Python, Django, PostgreSQL)
        resume2 = "Experienced in Python, Django web framework, and PostgreSQL database queries."
        scores2 = alz.score_resume(resume2, jd)
        self.assertIn("Python", scores2['matched_skills'])
        self.assertIn("Django", scores2['matched_skills'])
        self.assertIn("PostgreSQL", scores2['matched_skills'])
        self.assertEqual(len(scores2['missing_skills']), 0)
        self.assertEqual(scores2['skill_score'], 100.0)
        self.assertGreater(scores2['overall_score'], scores1['overall_score'])

if __name__ == '__main__':
    unittest.main()
