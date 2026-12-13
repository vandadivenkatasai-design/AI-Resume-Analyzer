from flask import Flask, render_template, request
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

SKILLS = [
    "Python", "Java", "JavaScript", "HTML", "CSS",
    "SQL", "MySQL", "Flask", "Django", "React",
    "Node.js", "Power BI", "Excel", "Tableau",
    "Machine Learning", "Deep Learning",
    "Data Analysis", "Pandas", "NumPy",
    "Git", "GitHub", "AWS", "Docker",
    "Communication", "Problem Solving"
]


def extract_text(file):
    reader = PdfReader(file)
    text = ""

    for page in reader.pages:
        text += (page.extract_text() or "") + "\n"

    return text


def calculate_score(resume, job_description):
    try:
        vectorizer = TfidfVectorizer(
            stop_words="english"
        )

        vectors = vectorizer.fit_transform(
            [resume, job_description]
        )

        score = cosine_similarity(
            vectors[0:1], vectors[1:2]
        )[0][0]

        return round(float(score) * 100, 2)

    except ValueError:
        return 0


def find_skills(text):
    return [
        skill for skill in SKILLS
        if re.search(
            r"(?<!\w)" + re.escape(skill) + r"(?!\w)",
            text,
            re.IGNORECASE
        )
    ]


@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        resume = request.files.get("resume")
        job_description = request.form.get(
            "job_description", ""
        ).strip()

        if not resume or not job_description:
            return render_template(
                "index.html",
                error="Please upload a resume and enter a job description."
            )

        if not resume.filename.lower().endswith(".pdf"):
            return render_template(
                "index.html",
                error="Please upload a PDF file."
            )

        try:
            resume_text = extract_text(resume)

            if not resume_text.strip():
                return render_template(
                    "index.html",
                    error="No readable text found in the PDF."
                )

            score = calculate_score(
                resume_text, job_description
            )

            resume_skills = find_skills(resume_text)
            required_skills = find_skills(job_description)

            matched_skills = [
                skill for skill in required_skills
                if skill in resume_skills
            ]

            missing_skills = [
                skill for skill in required_skills
                if skill not in resume_skills
            ]

            return render_template(
                "index.html",
                score=score,
                matched_skills=matched_skills,
                missing_skills=missing_skills,
                resume_skills=resume_skills
            )

        except Exception:
            return render_template(
                "index.html",
                error="Unable to read the PDF. Please try another file."
            )

    return render_template("index.html")


@app.errorhandler(413)
def file_too_large(error):
    return render_template(
        "index.html",
        error="File size must be below 5 MB."
    ), 413


if __name__ == "__main__":
    app.run(debug=True)