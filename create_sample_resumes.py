import os
import subprocess
import sys

# Ensure reportlab is installed for PDF generation
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
except ImportError:
    print("Installing reportlab for sample PDF generation...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "reportlab"])
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def create_pdf(filename, title, content_paragraphs):
    """Creates a clean PDF file with the given content."""
    doc = SimpleDocTemplate(filename, pagesize=letter, rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54)
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=22,
        spaceAfter=15,
        textColor='#1e293b'
    )
    
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        spaceAfter=10,
        textColor='#334155'
    )
    
    story = []
    
    # Add title
    story.append(Paragraph(title, title_style))
    story.append(Spacer(1, 10))
    
    # Add paragraphs
    for p_text in content_paragraphs:
        # Simple HTML sanitization/conversion for ReportLab Paragraphs (supports <b>, <i>, etc.)
        p_text_formatted = p_text.replace("\n", "<br/>")
        story.append(Paragraph(p_text_formatted, body_style))
        
    doc.build(story)
    print(f"Created PDF resume: {filename}")

def create_txt(filename, text_content):
    """Creates a plain text resume."""
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(text_content)
    print(f"Created TXT resume: {filename}")

def main():
    # Make directory for sample resumes
    output_dir = "sample_resumes"
    os.makedirs(output_dir, exist_ok=True)
    
    # Candidate 1: Jane Doe - Python Developer (Matches Demo Job Profile perfectly)
    jane_title = "Jane Doe - Resume"
    jane_paragraphs = [
        "<b>Jane Doe</b><br/>Email: jane.doe.dev@gmail.com<br/>Phone: +1-555-0199<br/>Github: github.com/janedoedev",
        "<b>PROFESSIONAL SUMMARY</b><br/>Dynamic and details-oriented Python Software Engineer with 4 years of professional experience designing, building, and deploying scalable web applications and data pipelines. Adept at database tuning, REST API design, and cloud architecture.",
        "<b>TECHNICAL SKILLS</b><br/>"
        "• <b>Languages:</b> Python, SQL, JavaScript, HTML, CSS<br/>"
        "• <b>Frameworks:</b> Django, Flask, FastAPI, React<br/>"
        "• <b>Databases:</b> PostgreSQL, MySQL, Redis<br/>"
        "• <b>Cloud & DevOps:</b> Docker, Git, CI/CD, AWS (S3, EC2), Linux",
        "<b>WORK EXPERIENCE</b><br/>"
        "<b>Python Software Engineer | TechSolutions Inc. | 2024 - Present</b><br/>"
        "• Developed and optimized high-throughput REST APIs using Django and FastAPI, reducing response latency by 30%.<br/>"
        "• Engineered ETL pipelines utilizing Pandas to ingest, parse, and analyze customer behavior data sets, scaling storage to PostgreSQL databases.<br/>"
        "• Containerized development stacks using Docker, creating smooth workflows from local machines to AWS servers through GitHub Actions CI/CD pipeline.",
        "<b>Software Developer | InnovateWeb | 2022 - 2024</b><br/>"
        "• Maintained and enhanced a frontend web portal built with React and JavaScript, linking data to Python Flask backends.<br/>"
        "• Authored unit tests to increase coverage from 60% to 92%, resulting in a 40% reduction in production hotfixes."
    ]
    create_pdf(os.path.join(output_dir, "Jane_Doe_Python_Developer.pdf"), jane_title, jane_paragraphs)
    
    # Candidate 2: John Smith - Java Developer (Medium match, different stack but dev skills)
    john_title = "John Smith - Curriculum Vitae"
    john_paragraphs = [
        "<b>John Smith</b><br/>Email: j.smith.java@yahoo.com<br/>Phone: +1-555-0245<br/>LinkedIn: linkedin.com/in/johnsmithjava",
        "<b>PROFESSIONAL SUMMARY</b><br/>Experienced Software Engineer specializing in enterprise Java technologies. Experienced in microservices architectures, cloud platforms, and building resilient database systems. Strong advocate of agile methodologies and unit testing.",
        "<b>TECHNICAL SKILLS</b><br/>"
        "• <b>Languages:</b> Java, SQL, Bash / Shell<br/>"
        "• <b>Frameworks:</b> Spring Boot, Spring Security, Hibernate<br/>"
        "• <b>Databases:</b> MySQL, Cassandra, Redis<br/>"
        "• <b>Cloud & DevOps:</b> AWS, Kubernetes, Jenkins, Git, Docker, Linux",
        "<b>WORK EXPERIENCE</b><br/>"
        "<b>Senior Java Developer | Enterprise Systems Ltd | 2023 - Present</b><br/>"
        "• Designed and maintained microservices using Spring Boot, managing communication protocols with REST APIs and Kubernetes orchestration.<br/>"
        "• Orchestrated SQL query tuning and index optimization on MySQL, improving database retrieval speeds by 25%.<br/>"
        "• Integrated Jenkins CI/CD pipelines to build and deploy Docker images to AWS cloud clusters.",
        "<b>Java Software Developer | FinanceSoft | 2020 - 2023</b><br/>"
        "• Developed secure banking API endpoints using Hibernate and Spring Framework.<br/>"
        "• Actively participated in daily Scrum sprints, sprint planning, and system design reviews."
    ]
    create_pdf(os.path.join(output_dir, "John_Smith_Java_Developer.pdf"), john_title, john_paragraphs)

    # Candidate 3: Alice Johnson - Frontend Specialist (TXT Format - UI/UX focused)
    alice_text = """Alice Johnson
Email: alice.johnson.ui@gmail.com
Phone: +1-555-0388
Portfolio: alicecodes.dev

PROFESSIONAL SUMMARY
Creative and visual-focused Frontend Developer with 3+ years of experience specializing in single-page applications (SPAs), responsive layouts, and modern UI/UX design.

TECHNICAL SKILLS
- Languages: JavaScript, TypeScript, HTML, CSS, SQL
- Frameworks: React, Angular, Tailwind CSS, Bootstrap
- Tools: Git, GitHub, Figma, UI/UX design patterns, System Design
- Databases: MongoDB, SQLite

WORK EXPERIENCE
Lead UI Engineer | DesignVibe Studio | 2024 - Present
- Architected modular React components for high-traffic SaaS landing pages, improving page loading performance by 45%.
- Implemented responsive styling utilizing Tailwind CSS and worked closely with designers using Figma to deliver pixel-perfect UI/UX interfaces.
- Collaborated with Node.js backend developers to integrate REST APIs and WebSocket endpoints.

Frontend Web Developer | Pixels & Code | 2023 - 2024
- Created interactive interfaces using Angular and TypeScript.
- Configured GitHub repositories, handled pull requests, and automated deployment hosting configurations.
"""
    create_txt(os.path.join(output_dir, "Alice_Johnson_Frontend_Developer.txt"), alice_text)
    
    print("\nAll sample resumes generated successfully!")

if __name__ == "__main__":
    main()
