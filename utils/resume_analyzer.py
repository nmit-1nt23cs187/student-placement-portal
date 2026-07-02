import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ---------------- TEXT CLEANING ----------------
def clean_text(text):
    if not text:
        return ""

    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9\s+]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


# ---------------- PDF EXTRACTION ----------------
def extract_text_from_pdf(file):
    """
    Accepts:
    - file path (str)
    - file-like object (Flask upload)
    """
    try:
        from PyPDF2 import PdfReader

        reader = PdfReader(file)

        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + " "

        return clean_text(text)

    except Exception as e:
        print("PDF extraction error:", e)
        return ""


# ---------------- AI MATCHING ENGINE ----------------
def analyze_resume_against_job(resume_text, job_text):

    resume_text = clean_text(resume_text)
    job_text = clean_text(job_text)

    # ---------------- SAFETY CHECK ----------------
    if not resume_text or not job_text:
        return {
            "match_score": 0,
            "job_fit": "LOW",
            "missing_skills": [],
            "resume_skills": [],
            "suggestions": ["Resume or job description is empty or unreadable"]
        }

    # ---------------- TF-IDF MODEL ----------------
    try:
        vectorizer = TfidfVectorizer(stop_words="english")
        vectors = vectorizer.fit_transform([resume_text, job_text])
        similarity = cosine_similarity(vectors[0], vectors[1])[0][0]
    except Exception as e:
        print("TF-IDF error:", e)
        similarity = 0

    score = int(similarity * 100)

    # ---------------- SKILL SET ----------------
    common_skills = [
        "python", "java", "c", "c++", "sql", "mysql",
        "flask", "django", "react", "node",
        "machine learning", "ai", "data science",
        "html", "css", "javascript"
    ]

    resume_skills = [s for s in common_skills if s in resume_text]
    job_skills = [s for s in common_skills if s in job_text]

    missing_skills = list(set(job_skills) - set(resume_skills))

    # ---------------- SCORE BOOST ----------------
    score = min(100, score + len(resume_skills) * 2)

    # ---------------- JOB FIT LABEL ----------------
    if score >= 75:
        job_fit = "HIGH"
    elif score >= 50:
        job_fit = "MEDIUM"
    else:
        job_fit = "LOW"

    # ---------------- SUGGESTIONS ----------------
    suggestions = []

    if score < 50:
        suggestions.append("Improve keyword match with job description")

    if missing_skills:
        suggestions.append("Add missing skills: " + ", ".join(missing_skills[:5]))

    if "project" not in resume_text:
        suggestions.append("Add projects section to improve ATS score")

    if "experience" not in resume_text:
        suggestions.append("Add experience/internship section")

    return {
        "match_score": score,
        "job_fit": job_fit,
        "missing_skills": missing_skills,
        "resume_skills": resume_skills,
        "suggestions": suggestions
    }