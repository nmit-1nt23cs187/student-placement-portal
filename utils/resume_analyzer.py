import re
import PyPDF2
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---------------- SKILLS DATABASE ----------------
TECHNICAL_SKILLS = [
    "python", "java", "c", "c++", "sql", "mysql", "postgresql",
    "html", "css", "javascript", "typescript",
    "react", "angular", "vue", "node", "express",
    "flask", "django", "fastapi",
    "machine learning", "deep learning", "ai", "data science",
    "pandas", "numpy", "matplotlib", "seaborn",
    "tensorflow", "pytorch",
    "git", "github", "docker", "kubernetes",
    "aws", "azure", "gcp",
    "rest api", "graphql",
    "linux", "bash"
]

SOFT_SKILLS = [
    "communication", "teamwork", "leadership",
    "problem solving", "critical thinking",
    "time management", "adaptability",
    "creativity", "collaboration"
]

# ---------------- TEXT CLEANING ----------------
def clean_text(text):
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


# ---------------- SKILL EXTRACTION ----------------
def extract_skills(text, skill_list):
    found = []
    for skill in skill_list:
        pattern = rf"\b{re.escape(skill)}\b"
        if re.search(pattern, text):
            found.append(skill)
    return found


# ---------------- SECTION DETECTION ----------------
def detect_sections(text):
    return {
        "education": bool(re.search(r"\beducation\b", text)),
        "experience": bool(re.search(r"\bexperience\b", text)),
        "projects": bool(re.search(r"\bprojects?\b", text)),
        "skills": bool(re.search(r"\bskills?\b", text)),
        "certifications": bool(re.search(r"\bcertifications?\b", text))
    }


# ---------------- EXPLANATION ----------------
def generate_explanation(score):
    if score >= 75:
        return "Strong match — resume aligns well with job."
    elif score >= 50:
        return "Moderate match — improvements needed."
    else:
        return "Low match — resume needs major improvement."


# ---------------- PDF EXTRACTION ----------------
def extract_text_from_pdf(file_path):
    text = ""
    try:
        with open(file_path, "rb") as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text
    except Exception as e:
        print("PDF error:", e)

    return text


# ---------------- ATS ANALYSIS ----------------
def analyze_resume(resume_text, job_text):

    resume_text = clean_text(resume_text)
    job_text = clean_text(job_text)

    if not resume_text or not job_text:
        return {
            "ats_score": 0,
            "job_fit": "LOW",
            "matched_skills": [],
            "missing_skills": [],
            "soft_skills": [],
            "sections": {},
            "suggestions": ["Empty resume or job description"],
            "explanation": "No data"
        }

    # TF-IDF similarity
    try:
        vectorizer = TfidfVectorizer(stop_words="english")
        vectors = vectorizer.fit_transform([resume_text, job_text])
        similarity = cosine_similarity(vectors[0], vectors[1])[0][0]
    except:
        similarity = 0

    resume_skills = extract_skills(resume_text, TECHNICAL_SKILLS)
    job_skills = extract_skills(job_text, TECHNICAL_SKILLS)
    soft_skills = extract_skills(resume_text, SOFT_SKILLS)

    matched_skills = list(set(resume_skills) & set(job_skills))
    missing_skills = list(set(job_skills) - set(resume_skills))

    sections = detect_sections(resume_text)

    section_score = (sum(sections.values()) / len(sections)) * 20
    skill_score = (len(matched_skills) / len(job_skills)) * 50 if job_skills else 0
    text_score = similarity * 30

    ats_score = int(min(100, section_score + skill_score + text_score))

    if ats_score >= 75:
        job_fit = "HIGH"
    elif ats_score >= 50:
        job_fit = "MEDIUM"
    else:
        job_fit = "LOW"

    suggestions = []

    if missing_skills:
        suggestions.append("Add skills: " + ", ".join(missing_skills[:5]))

    if not sections.get("projects"):
        suggestions.append("Add Projects section")

    if not sections.get("experience"):
        suggestions.append("Add Experience section")

    if not soft_skills:
        suggestions.append("Add soft skills")

    return {
        "ats_score": ats_score,
        "job_fit": job_fit,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "soft_skills": soft_skills,
        "sections": sections,
        "suggestions": suggestions,
        "explanation": generate_explanation(ats_score)
    }


# ---------------- JOB MATCHING (FIXED) ----------------
def calculate_job_match(resume_text, jobs):

    results = []

    for job in jobs:

        title = job.get("title", "")
        description = job.get("description", "")
        company = job.get("company") or job.get("company_name") or job.get("companyName", "")

        job_text = f"{title} {description}"

        analysis = analyze_resume(resume_text, job_text)

        results.append({
            "job_id": str(job.get("_id", "")),   # FIXED (NO KeyError)
            "title": title,
            "company": company,
            "score": analysis["ats_score"],
            "job_fit": analysis["job_fit"],
            "missing_skills": analysis["missing_skills"]
        })

    return sorted(results, key=lambda x: x["score"], reverse=True)