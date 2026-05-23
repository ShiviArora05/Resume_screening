import re
import os
from pypdf import PdfReader

# Regular expressions for contact details
EMAIL_REGEX = re.compile(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+')
# Supports formats: +1-123-456-7890, +91 9876543210, (123) 456-7890, 123-456-7890, 10-digit formats etc.
PHONE_REGEX = re.compile(
    r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}|\+?\d{2}[-.\s]?\d{5}[-.\s]?\d{5}'
)

def extract_text_from_pdf(pdf_path):
    """Extracts all text from a PDF file using pypdf."""
    text = ""
    try:
        reader = PdfReader(pdf_path)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception as e:
        print(f"Error reading PDF {pdf_path}: {e}")
    return text

def extract_text_from_txt(txt_path):
    """Extracts text from a TXT file, trying different encodings."""
    for encoding in ('utf-8', 'latin-1', 'utf-16'):
        try:
            with open(txt_path, 'r', encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
        except Exception as e:
            print(f"Error reading TXT {txt_path}: {e}")
            break
    return ""

def clean_filename_to_name(filename):
    """Cleans up a filename to extract a probable candidate name."""
    # Remove file extension
    base_name = os.path.splitext(filename)[0]
    
    # Remove common words like "resume", "cv", "pdf", "docx", "screening", "updated", "final"
    words_to_remove = ["resume", "cv", "updated", "final", "job", "applicant", "profile", "hiring"]
    
    # Replace separators with spaces
    cleaned = re.sub(r'[-_]', ' ', base_name)
    
    # Remove digits (e.g. "John Doe 2026")
    cleaned = re.sub(r'\d+', '', cleaned)
    
    # Clean up spaces
    words = cleaned.split()
    filtered_words = [w for w in words if w.lower() not in words_to_remove]
    
    if filtered_words:
        # Title case the remaining words
        return " ".join(filtered_words).title()
    else:
        return "Candidate"

def extract_candidate_name(text, filename):
    """
    Heuristically extracts candidate's name.
    Checks the first few lines of the resume text for name patterns.
    Falls back to cleaning the filename.
    """
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    
    # Check first 5 non-empty lines for a probable name
    name_candidate = None
    for line in lines[:5]:
        # A valid name line should:
        # - Be short (between 5 and 30 characters)
        # - Contain 2 to 3 words
        # - Contain only letters and spaces (no digits, email patterns, URLs, etc.)
        # - Not contain common resume section headings (e.g., "education", "experience")
        clean_line = re.sub(r'\s+', ' ', line)
        words = clean_line.split()
        
        if 2 <= len(words) <= 3:
            # Check if all words are letters and starts with uppercase (or just letters)
            if all(word.isalpha() for word in words):
                # Ensure no common section labels
                lowercase_line = clean_line.lower()
                headers = ["resume", "curriculum", "vitae", "contact", "summary", "profile", "email", "phone"]
                if not any(h in lowercase_line for h in headers):
                    name_candidate = clean_line
                    break
                    
    if name_candidate:
        return name_candidate.title()
    
    # Fallback to cleaning the filename
    return clean_filename_to_name(filename)

def extract_contacts(text):
    """Extracts email and phone number from text using regex."""
    emails = EMAIL_REGEX.findall(text)
    phones = PHONE_REGEX.findall(text)
    
    email = emails[0] if emails else None
    phone = phones[0] if phones else None
    
    # Basic clean-up on phone
    if phone:
        phone = re.sub(r'\s+', ' ', phone).strip()
        
    return email, phone

def extract_resume_info(file_path):
    """
    Main function to extract text, name, and contact details from a file path.
    Supports PDF and TXT.
    """
    filename = os.path.basename(file_path)
    ext = os.path.splitext(filename)[1].lower()
    
    if ext == '.pdf':
        text = extract_text_from_pdf(file_path)
    elif ext == '.txt':
        text = extract_text_from_txt(file_path)
    else:
        text = ""
        
    if not text:
        return None
        
    name = extract_candidate_name(text, filename)
    email, phone = extract_contacts(text)
    
    return {
        "name": name,
        "email": email,
        "phone": phone,
        "text": text,
        "filename": filename
    }
