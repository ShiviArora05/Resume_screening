import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Stopwords to filter out for custom keyword extraction
STOPWORDS = {
    "i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your", "yours", "yourself", "yourselves",
    "he", "him", "his", "himself", "she", "her", "hers", "herself", "it", "its", "itself", "they", "them", "their",
    "theirs", "themselves", "what", "which", "who", "whom", "this", "that", "these", "those", "am", "is", "are",
    "was", "were", "be", "been", "being", "have", "has", "had", "having", "do", "does", "did", "doing", "a", "an",
    "the", "and", "but", "if", "or", "because", "as", "until", "while", "of", "at", "by", "for", "with", "about",
    "against", "between", "into", "through", "during", "before", "after", "above", "below", "to", "from", "up",
    "down", "in", "out", "on", "off", "over", "under", "again", "further", "then", "once", "here", "there", "when",
    "where", "why", "how", "all", "any", "both", "each", "few", "more", "most", "other", "some", "such", "no", "nor",
    "not", "only", "own", "same", "so", "than", "too", "very", "s", "t", "can", "will", "just", "don", "should", "now",
    "experience", "work", "role", "team", "company", "candidate", "skills", "job", "description", "required", "requirements",
    "qualification", "qualifications", "responsibilities", "ability", "strong", "knowledge", "years", "working"
}

# Predefined dictionary of skills mapped to their standard representation and search regexes
# Short acronyms (like go, r, ml, ai, cv) must use exact word boundaries to avoid matching inside other words.
SKILLS_DB = {
    # Programming Languages
    "Python": r"\bpython\b",
    "Java": r"\bjava\b",
    "C++": r"\bc\+\+",
    "C#": r"\bc#\b",
    "C": r"\bc\b(?!\+\+|#)",
    "JavaScript": r"\bjavascript\b|\bjs\b",
    "TypeScript": r"\btypescript\b|\bts\b",
    "Ruby": r"\bruby\b",
    "PHP": r"\bphp\b",
    "Swift": r"\bswift\b",
    "Go / Golang": r"\bgo\b|\bgolang\b",
    "Rust": r"\brust\b",
    "Kotlin": r"\bkotlin\b",
    "Scala": r"\bscala\b",
    "R": r"\br\b",
    "HTML / CSS": r"\bhtml5?\b|\bcss3?\b",
    "SQL": r"\bsql\b",
    "MATLAB": r"\bmatlab\b",
    "Bash / Shell": r"\bbash\b|\bshell\b",
    "Solidity": r"\bsolidity\b",

    # Web Frameworks & Libraries
    "React": r"\breact(?:\.js)?\b|\breactjs\b",
    "Angular": r"\bangular(?:\.js)?\b|\bangularjs\b",
    "Vue": r"\bvue(?:\.js)?\b|\bvuejs\b",
    "Svelte": r"\bsvelte\b",
    "Django": r"\bdjango\b",
    "Flask": r"\bflask\b",
    "FastAPI": r"\bfastapi\b",
    "Node.js": r"\bnode(?:\.js)?\b|\bnodejs\b",
    "Express.js": r"\bexpress(?:\.js)?\b|\bexpressjs\b",
    "Next.js": r"\bnext(?:\.js)?\b|\bnextjs\b",
    "Spring Boot": r"\bspring\s*boot\b",
    "ASP.NET": r"\basp\.net\b|\b\.net\s*core\b",
    "Laravel": r"\blaravel\b",
    "jQuery": r"\bjquery\b",
    "Bootstrap": r"\bbootstrap\b",
    "Tailwind CSS": r"\btailwind\b",
    "Redux": r"\bredux\b",
    "GraphQL": r"\bgraphql\b",
    
    # Data Science, AI & ML
    "Machine Learning": r"\bmachine\s*learning\b|\bml\b",
    "Deep Learning": r"\bdeep\s*learning\b|\bdl\b",
    "Artificial Intelligence": r"\bartificial\s*intelligence\b|\bai\b",
    "NLP": r"\bnlp\b|\bnatural\s*language\s*processing\b",
    "Computer Vision": r"\bcomputer\s*vision\b|\bcv\b",
    "Pandas": r"\bpandas\b",
    "NumPy": r"\bnumpy\b",
    "Scikit-learn": r"\bscikit-learn\b|\bsklearn\b",
    "TensorFlow": r"\btensorflow\b|\btf\b",
    "PyTorch": r"\bpy\s*torch\b|\bpy-torch\b",
    "Keras": r"\bkeras\b",
    "OpenCV": r"\bopencv\b",
    "Tableau": r"\btableau\b",
    "Power BI": r"\bpower\s*bi\b",
    "Hadoop": r"\bhadoop\b",
    "Spark": r"\bspark\b|\bpyspark\b",
    "Data Analysis": r"\bdata\s*analys(?:is|ytics)\b",
    "Data Science": r"\bdata\s*science\b",
    "Statistics": r"\bstatistics\b|\bstats\b",
    "NLTK": r"\bnltk\b",
    "SpaCy": r"\bspacy\b",

    # Cloud & DevOps
    "AWS": r"\baws\b|\bamazon\s*web\s*services\b",
    "Azure": r"\bazure\b",
    "Google Cloud (GCP)": r"\bgcp\b|\bgoogle\s*cloud\b",
    "Docker": r"\bdocker\b",
    "Kubernetes": r"\bkubernetes\b|\bk8s\b",
    "Terraform": r"\bterraform\b",
    "Ansible": r"\bansible\b",
    "Jenkins": r"\bjenkins\b",
    "CI/CD": r"\bci\s*/?\s*cd\b|\bcontinuous\s*integration\b",
    "Git": r"\bgit\b",
    "GitHub": r"\bgithub\b",
    "GitLab": r"\bgitlab\b",
    "Linux": r"\blinux\b",
    "Kubernetes / K8s": r"\bk8s\b",
    "Nginx": r"\bnginx\b",
    "Apache": r"\bapache\b",
    "Prometheus": r"\bprometheus\b",
    "Grafana": r"\bgrafana\b",

    # Databases
    "PostgreSQL": r"\bpostgres(?:ql)?\b",
    "MySQL": r"\bmysql\b",
    "SQLite": r"\bsqlite\b",
    "MongoDB": r"\bmongo(?:db)?\b",
    "Redis": r"\bredis\b",
    "Elasticsearch": r"\belasticsearch\b",
    "Cassandra": r"\bcassandra\b",
    "DynamoDB": r"\bdynamodb\b",
    "Firebase": r"\bfirebase\b",
    "Oracle": r"\boracle\b",

    # Architecture, APIs & Methodologies
    "REST API": r"\brest(?:ful)?\s*api\b|\brest\s*web\s*service\b",
    "Microservices": r"\bmicroservice\b|\bmicroservices\b",
    "Agile": r"\bagile\b",
    "Scrum": r"\bscrum\b",
    "System Design": r"\bsystem\s*design\b",
    "Unit Testing": r"\bunit\s*test(?:ing)?\b",
    "TDD": r"\btdd\b|\btest\s*driven\b",
    "OOP": r"\boop\b|\bobject\s*oriented\b",
    "WebSockets": r"\bwebsockets?\b",
    "Docker Compose": r"\bdocker-compose\b",

    # Soft Skills & Management
    "Project Management": r"\bproject\s*management\b|\bpm\b",
    "UI/UX": r"\bui\s*/?\s*ux\b|\buiux\b",
    "Communication": r"\bcommunication\b",
    "Teamwork / Collaboration": r"\bteamwork\b|\bcollaboration\b|\bteam\s*player\b",
    "Problem Solving": r"\bproblem\s*solving\b",
    "Leadership": r"\bleadership\b",
    "Negotiation": r"\bnegotiation\b",
    "Presentation Skills": r"\bpresentation\b",
    "Critical Thinking": r"\bcritical\s*thinking\b"
}

def clean_text(text):
    """Cleans text for processing (lowercase, remove excess spaces)."""
    if not text:
        return ""
    text = text.lower()
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def extract_skills_from_text(text):
    """
    Extracts standard skills from text based on SKILLS_DB.
    Returns a set of matched skill names.
    """
    cleaned = clean_text(text)
    matched_skills = set()
    
    for skill_name, pattern in SKILLS_DB.items():
        if re.search(pattern, cleaned):
            matched_skills.add(skill_name)
            
    return matched_skills

def extract_custom_keywords(text, limit=15):
    """
    Extracts custom keywords from a job description or text
    by stripping stopwords and selecting unique, non-trivial words.
    """
    # Replace non-alphanumeric chars (keep - and / for compound words)
    cleaned = re.sub(r'[^a-zA-Z0-9\-\/]', ' ', text.lower())
    words = cleaned.split()
    
    keywords = []
    seen = set()
    for w in words:
        if len(w) > 3 and w not in STOPWORDS and not w.isdigit():
            if w not in seen:
                seen.add(w)
                keywords.append(w)
                if len(keywords) >= limit:
                    break
    return keywords

def calculate_cosine_similarity(text1, text2):
    """Calculates cosine similarity between two texts using TF-IDF."""
    try:
        vectorizer = TfidfVectorizer(stop_words='english')
        tfidf = vectorizer.fit_transform([text1, text2])
        similarity = cosine_similarity(tfidf[0:1], tfidf[1:2])
        return float(similarity[0][0])
    except Exception as e:
        print(f"Error calculating similarity: {e}")
        return 0.0

def score_resume(resume_text, job_desc_text, job_skills_input=None):
    """
    Scores a resume against a job description.
    
    Parameters:
    - resume_text: String, candidate's resume content.
    - job_desc_text: String, full job description.
    - job_skills_input: List/Set of skills explicitly requested (optional).
    
    Returns:
    - overall_score: (0 - 100) float
    - cosine_score: (0 - 100) float
    - skill_score: (0 - 100) float
    - matched_skills: List of matched skills
    - missing_skills: List of missing skills
    - extracted_resume_skills: List of all skills found in resume
    """
    # 1. Extract skills from Resume
    resume_skills = extract_skills_from_text(resume_text)
    
    # 2. Extract skills from Job Description
    if job_skills_input:
        # User explicitly supplied required skills
        job_skills = set(job_skills_input)
    else:
        # Automatically extract skills from the job description
        job_skills = extract_skills_from_text(job_desc_text)
        # If no standard skills were found, extract custom keywords
        if not job_skills:
            custom_jds = extract_custom_keywords(job_desc_text, limit=10)
            # Add to job skills (mock name)
            job_skills = set(custom_jds)
            
    # 3. Calculate skill match (what percentage of job description skills are in the resume)
    matched_skills = resume_skills.intersection(job_skills)
    missing_skills = job_skills.difference(resume_skills)
    
    if len(job_skills) > 0:
        skill_score = (len(matched_skills) / len(job_skills)) * 100.0
    else:
        skill_score = 0.0
        
    # 4. Calculate semantic match (Cosine similarity on full text)
    cosine_val = calculate_cosine_similarity(resume_text, job_desc_text)
    cosine_score = cosine_val * 100.0
    
    # 5. Overall Score computation
    # Weighted average: 60% skill match (direct requirement), 40% semantic match (context)
    if len(job_skills) == 0:
        # If job description contains no identifiable skills, rely fully on cosine
        overall_score = cosine_score
    else:
        overall_score = (skill_score * 0.60) + (cosine_score * 0.40)
        
    # Cap score at 100 and floor at 0
    overall_score = max(0.0, min(100.0, overall_score))
    
    return {
        "overall_score": round(overall_score, 1),
        "cosine_score": round(cosine_score, 1),
        "skill_score": round(skill_score, 1),
        "matched_skills": sorted(list(matched_skills)),
        "missing_skills": sorted(list(missing_skills)),
        "extracted_resume_skills": sorted(list(resume_skills))
    }
