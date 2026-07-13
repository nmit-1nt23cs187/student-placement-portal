"""
utils/ats_engine.py
-------------------
Advanced ATS Resume Matching Engine

Features
--------
✔ Skill Matching
✔ TF-IDF Keyword Matching
✔ Resume Section Analysis
✔ Experience Analysis
✔ Education Analysis
✔ Weighted ATS Score
✔ Suggestions Generation
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re


# =====================================================
# TECHNICAL SKILLS DATABASE
# =====================================================

TECHNICAL_SKILLS = [

    # Programming Languages
    "python",
    "java",
    "c",
    "c++",
    "c#",

    # Web
    "html",
    "css",
    "javascript",
    "typescript",
    "react",
    "angular",
    "vue",
    "node.js",
    "express",
    "flask",
    "django",

    # Databases
    "sql",
    "mysql",
    "postgresql",
    "mongodb",
    "oracle",

    # AI / ML
    "machine learning",
    "deep learning",
    "ai",
    "nlp",
    "tensorflow",
    "pytorch",
    "opencv",
    "scikit-learn",
    "pandas",
    "numpy",

    # Cloud & DevOps
    "docker",
    "kubernetes",
    "aws",
    "azure",
    "gcp",
    "git",
    "github",

    # CS Fundamentals
    "dsa",
    "oops",
    "operating system",
    "dbms",
    "computer networks",

    # APIs
    "rest api",
    "postman"
]
# =====================================================
# SOFT SKILLS
# =====================================================

SOFT_SKILLS = [

    "communication",

    "teamwork",

    "leadership",

    "problem solving",

    "critical thinking",

    "adaptability",

    "time management",

    "collaboration",

    "analytical thinking",

    "creativity"

]
# =====================================================
# SKILL SYNONYMS
# =====================================================

SKILL_SYNONYMS = {

    "js": "javascript",

    "node": "node.js",

    "ml": "machine learning",

    "dl": "deep learning",

    "cv": "computer vision",

    "ai/ml": "machine learning",

    "gitlab": "git",

    "postgres": "postgresql",

    "mongo": "mongodb"

}
def clean_text(text):

    if not text:

        return ""

    text = text.lower()

    for short, full in SKILL_SYNONYMS.items():

        text = text.replace(short, full)

    text = re.sub(
        r"[^a-z0-9+#.\s]",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()
def extract_soft_skills(text):

    text = clean_text(text)

    skills = []

    for skill in SOFT_SKILLS:

        if skill in text:

            skills.append(skill)

    return sorted(list(set(skills)))
# =====================================================
# EXTRACT SKILLS
# =====================================================

def extract_skills(text):
    """
    Extract all technical skills found in text.
    """

    text = clean_text(text)

    skills = []

    for skill in TECHNICAL_SKILLS:

        if skill.lower() in text:

            skills.append(skill)

    return sorted(list(set(skills)))
# =====================================================
# SKILL MATCH SCORE (45%)
# =====================================================

def calculate_skill_score(resume_skills, job_skills):
    """
    Calculates skill match percentage.
    Gives bonus for strong overall skill coverage.
    """

    if not job_skills:
        return 100, []

    matched = sorted(
        list(set(resume_skills) & set(job_skills))
    )

    match_percentage = (
        len(matched) /
        len(job_skills)
    ) * 100

    # Bonus based on number of resume skills
    bonus = min(len(resume_skills) * 2, 20)

    score = min(match_percentage + bonus, 100)

    return round(score, 2), matched

# =====================================================
# TF-IDF KEYWORD SCORE (20%)
# =====================================================

# =====================================================
# KEYWORD SCORE (20%)
# =====================================================

def calculate_text_similarity(
        resume_text,
        job_description
):

    documents = [
        clean_text(resume_text),
        clean_text(job_description)
    ]

    try:

        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True
        )

        vectors = vectorizer.fit_transform(documents)

        similarity = cosine_similarity(
            vectors[0],
            vectors[1]
        )[0][0]

        score = similarity * 100

        # Small bonus to avoid overly harsh scores
        score = min(score + 15, 100)

        return round(score, 2)

    except Exception:
        return 0

# =====================================================
# RESUME SECTION SCORE
# =====================================================

def calculate_section_score(resume_text):

    sections = [

        "education",
        "skills",
        "projects",
        "experience",
        "internship",
        "certifications",
        "achievement",
        "objective",
        "technical skills",
        "professional summary",
        "summary"
        
        

    ]

    text = clean_text(resume_text)

    found = sum(
        1 for section in sections
        if section in text
    )

    return round(
        (found / len(sections)) * 100,
        2
    )

# =====================================================
# EXPERIENCE SCORE
# =====================================================

def calculate_experience_score(resume_text):

    keywords = [

        "project",
        "projects",
        "developed",
        "built",
        "implemented",
        "designed",
        "github",
        "internship",
        "experience",
        "research",
        "hackathon",
        "team",
        "flask",
        "api",
        "mysql",

    ]

    text = clean_text(resume_text)

    count = sum(
        1 for word in keywords
        if word in text
    )

    return round(
        min((count / len(keywords)) * 100, 100),
        2
    )

# =====================================================
# EDUCATION SCORE (10%)
# =====================================================

def calculate_education_score(
        resume_text,
        job_description
):
    """
    Checks education-related keywords.
    """

    keywords = [

        "computer science",

        "engineering",

        "b.e",

        "b.tech",

        "cgpa",

        "college",

        "university"

    ]

    text = clean_text(resume_text)

    score = 0

    for word in keywords:

        if word in text:

            score += 1

    score = (
        score /
        len(keywords)
    ) * 100

    return round(min(score, 100), 2)
# =====================================================
# MAIN ATS ANALYSIS FUNCTION
# =====================================================

# =====================================================
# MAIN ATS ANALYSIS FUNCTION
# =====================================================

def analyze_resume(resume_text, job_description):
    """
    Main ATS Resume Analysis
    """

    # -----------------------------------
    # Extract Skills
    # -----------------------------------

    resume_skills = extract_skills(resume_text)
    job_skills = extract_skills(job_description)

    resume_soft_skills = extract_soft_skills(resume_text)
    job_soft_skills = extract_soft_skills(job_description)

    # -----------------------------------
    # Skill Matching
    # -----------------------------------

    skill_score, matched_skills = calculate_skill_score(
        resume_skills,
        job_skills
    )

    missing_skills = sorted(
        list(
            set(job_skills) -
            set(resume_skills)
        )
    )

    # -----------------------------------
    # Soft Skill Matching
    # -----------------------------------

    missing_soft_skills = sorted(
        list(
            set(job_soft_skills) -
            set(resume_soft_skills)
        )
    )

    # -----------------------------------
    # Keyword Matching
    # -----------------------------------

    keyword_score = calculate_text_similarity(
        resume_text,
        job_description
    )

    # -----------------------------------
    # Resume Sections
    # -----------------------------------

    section_score = calculate_section_score(
        resume_text
    )

    # -----------------------------------
    # Experience
    # -----------------------------------

    experience_score = calculate_experience_score(
        resume_text
    )

    # -----------------------------------
    # Education
    # -----------------------------------

    education_score = calculate_education_score(
        resume_text,
        job_description
    )

    # -----------------------------------
    # Final ATS Score
    # -----------------------------------

    final_score = (

        (skill_score * 0.45)

        +

        (keyword_score * 0.20)

        +

        (experience_score * 0.15)

        +

        (section_score * 0.10)

        +

        (education_score * 0.10)

    )

    final_score = round(
        min(final_score, 100),
        2
    )

    # -----------------------------------
    # Suggestions
    # -----------------------------------

    suggestions = []

    if missing_skills:
        suggestions.append(
            "Add technical skills: " +
            ", ".join(missing_skills)
        )

    if missing_soft_skills:
        suggestions.append(
            "Highlight soft skills like " +
            ", ".join(missing_soft_skills)
        )

    if keyword_score < 50:
        suggestions.append(
            "Use more keywords from the job description."
        )

    if experience_score < 60:
        suggestions.append(
            "Highlight projects, internships and practical experience."
        )

    if section_score < 70:
        suggestions.append(
            "Include complete resume sections such as Education, Skills, Projects and Experience."
        )

    if education_score < 70:
        suggestions.append(
            "Clearly mention your degree, college, CGPA and graduation year."
        )

    if skill_score < 60:
        suggestions.append(
            "Improve technical skills relevant to this role."
        )

    if not suggestions:
        suggestions.append(
            "Excellent resume! Keep it updated with your latest projects and achievements."
        )

    # -----------------------------------
    # Return Result
    # -----------------------------------

    return {

        "ats_score": final_score,

        "skill_score": skill_score,

        "keyword_score": keyword_score,

        "section_score": section_score,

        "experience_score": experience_score,

        "education_score": education_score,

        "matched_skills": matched_skills,

        "missing_skills": missing_skills,

        "resume_skills": resume_skills,

        "job_skills": job_skills,

        "resume_soft_skills": resume_soft_skills,

        "job_soft_skills": job_soft_skills,

        "suggestions": suggestions

    }


