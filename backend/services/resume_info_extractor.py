# backend/services/resume_info_extractor.py

import re
import unicodedata
import spacy

nlp = spacy.load("en_core_web_sm")

EMAIL_REGEX = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
PHONE_REGEX = r"\+?\d[\d\s\-\(\)]{7,}\d"


SKILL_LIST = [
    "Python",
    "PyTorch",
    "TensorFlow",
    "FastAPI",
    "Docker",
    "React",
    "JavaScript",
    "Node.js",
    "SQL",
    "PostgreSQL",
    "AWS",
    "Linux",
    "Git",
    "REST",
    "CI/CD",
    "MLflow"
]

def clean_text(text):
    """
    Remove unwanted symbols/icons from OCR output.
    """
    cleaned = "".join(
        c if unicodedata.category(c)[0] in ("L", "N", "P", "Z")
        else " "
        for c in text
    )
    return cleaned

# --------------------------------------------------
# EMAIL
# --------------------------------------------------

def extract_email(text):
    cleaned = clean_text(text)
    cleaned = re.sub(
        r"\benvelope\b",
        " ",
        cleaned,
        flags=re.I
    )
    cleaned = re.sub(
        r"\s+",
        " ",
        cleaned
    )
    matches = re.findall(
        EMAIL_REGEX,
        cleaned
    )
    return matches[0] if matches else None

# --------------------------------------------------
# PHONE
# --------------------------------------------------

def extract_phone(text):
    cleaned = clean_text(text)
    cleaned = re.sub(
        r"\s+",
        " ",
        cleaned
    )
    matches = re.findall(
        PHONE_REGEX,
        cleaned
    )
    if matches:
        return matches[0].strip()
    return None

# --------------------------------------------------
# NAME EXTRACTION
# --------------------------------------------------

def extract_name(text):
    """
    Resume name extraction:
    Priority:
    1. First header line
    2. spaCy fallback
    """
    cleaned = clean_text(text)
    lines = [
        line.strip()
        for line in cleaned.split("\n")
        if line.strip()
    ]

    # -----------------------------
    # Stage 1: Header detection
    # -----------------------------

    for line in lines[:5]:
        # remove separators
        candidate = re.sub(
            r"[|•\-_:]",
            " ",
            line
        )
        candidate = re.sub(
            r"\s+",
            " ",
            candidate
        ).strip()
        words = candidate.split()

        # Reject contact lines
        if (
            "@" in candidate
            or re.search(r"\d", candidate)
        ):
            continue

        # Remove common job titles
        titles = [
            "founder",
            "engineer",
            "developer",
            "intern",
            "student",
            "manager",
            "designer",
            "analyst",
            "qa",
            "software"
        ]

        words = [
            w for w in words
            if w.lower() not in titles
        ]
        candidate = " ".join(words)

        # Name characteristics
        if (
            2 <= len(words) <= 5
            and all(
                w.isalpha()
                for w in words
            )
        ):
            return candidate.title()

    # -----------------------------
    # Stage 2: spaCy fallback
    # -----------------------------

    doc = nlp(cleaned)
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            return ent.text.strip()
    return None

# --------------------------------------------------
# SKILLS
# --------------------------------------------------

def extract_skills(
    text,
    skill_list=SKILL_LIST
):
    cleaned = clean_text(text)
    cleaned = cleaned.lower()
    found = []

    for skill in skill_list:
        if re.search(
            rf"\b{re.escape(skill.lower())}\b",
            cleaned
        ):
            found.append(skill)
    return found

# --------------------------------------------------
# FINAL OUTPUT
# --------------------------------------------------

def extract_resume_info(text):
    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": extract_skills(text)
    }