import csv
import io
import os
import re
from collections import Counter
from math import sqrt
from pathlib import Path

from docx import Document
from flask import Flask, flash, redirect, render_template, request, send_file, session, url_for
from pypdf import PdfReader
from werkzeug.exceptions import RequestEntityTooLarge

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "local-demo-key-change-before-deployment")
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}
SKILLS = [
    "python", "java", "c++", "c", "flask", "django", "fastapi", "html", "css",
    "javascript", "typescript", "react", "node.js", "sql", "mysql", "sqlite", "mongodb",
    "machine learning", "deep learning", "nlp", "scikit-learn", "tensorflow", "pytorch",
    "pandas", "numpy", "matplotlib", "excel", "power bi", "git", "github", "data analysis",
    "data visualization", "statistics", "communication", "problem solving", "aws", "docker",
    "linux", "rest api", "api", "oop", "computer networks", "cybersecurity", "embedded systems",
    "arduino", "c++", "leadership", "project management"
]

def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text(file_storage, extension: str) -> str:
    """Extract text from an uploaded file without saving the original resume to disk."""
    file_storage.stream.seek(0)
    if extension == "pdf":
        reader = PdfReader(file_storage.stream)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if extension == "docx":
        document = Document(file_storage.stream)
        parts = [paragraph.text for paragraph in document.paragraphs]
        for table in document.tables:
            for row in table.rows:
                parts.append(" ".join(cell.text for cell in row.cells))
        return "\n".join(parts)
    return file_storage.stream.read().decode("utf-8", errors="ignore")

def find_skills(text: str) -> list[str]:
    lowered = text.lower()
    found = []
    for skill in SKILLS:
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, lowered):
            found.append(skill)
    return found

def vectorize(text: str) -> Counter:
    words = re.findall(r"[a-zA-Z+#.]+", text.lower())
    tokens = words + [words[i] + "_" + words[i + 1] for i in range(len(words) - 1)]
    return Counter(tokens)

def cosine_similarity(text_a: str, text_b: str) -> float:
    a, b = vectorize(text_a), vectorize(text_b)
    if not a or not b:
        return 0.0
    dot = sum(value * b.get(key, 0) for key, value in a.items())
    denominator = sqrt(sum(v * v for v in a.values())) * sqrt(sum(v * v for v in b.values()))
    return (dot / denominator) * 100 if denominator else 0.0

def candidate_details(filename: str, text: str, jd_text: str, jd_skills: list[str]) -> dict:
    resume_skills = find_skills(text)
    matched = [skill for skill in jd_skills if skill in resume_skills]
    missing = [skill for skill in jd_skills if skill not in resume_skills]
    skill_score = len(matched) / len(jd_skills) * 100 if jd_skills else 0.0
    similarity = cosine_similarity(jd_text, text)
    final_score = round(0.70 * skill_score + 0.30 * similarity, 2)
    exp_match = re.search(r"(\d+(?:\.\d+)?)\s*\+?\s*years?", text, re.I)
    experience = exp_match.group(1) if exp_match else "Not detected"
    education_terms = ["b.tech", "btech", "bachelor", "bca", "mca", "master", "mba", "b.sc", "m.sc", "phd"]
    education = [term for term in education_terms if term in text.lower()]
    return {
        "candidate_name": Path(filename).stem, "file_name": filename,
        "score": final_score, "skill_score": round(skill_score, 2),
        "similarity_score": round(similarity, 2), "matched_skills": matched,
        "missing_skills": missing, "education": education or ["Not detected"],
        "experience": experience,
    }

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        jd_text = request.form.get("job_description", "").strip()
        uploads = [file for file in request.files.getlist("resumes") if file and file.filename]
        if len(jd_text) < 30:
            flash("Please enter a job description with at least 30 characters.", "error")
            return redirect(url_for("index"))
        if not uploads:
            flash("Please select at least one resume.", "error")
            return redirect(url_for("index"))
        jd_skills = find_skills(jd_text)
        results, errors = [], []
        for uploaded in uploads:
            filename = uploaded.filename or "resume"
            if not allowed_file(filename):
                errors.append(f"{filename}: unsupported file type")
                continue
            extension = filename.rsplit(".", 1)[1].lower()
            try:
                resume_text = extract_text(uploaded, extension)
                if not resume_text.strip():
                    errors.append(f"{filename}: no readable text found (scanned PDFs need OCR)")
                    continue
                results.append(candidate_details(filename, resume_text, jd_text, jd_skills))
            except Exception:
                errors.append(f"{filename}: could not be read; check that the file is valid")
        if not results:
            for error in errors:
                flash(error, "error")
            flash("No readable resumes were found. Use text-based PDF, DOCX, or TXT files.", "error")
            return redirect(url_for("index"))
        results.sort(key=lambda item: item["score"], reverse=True)
        for rank, item in enumerate(results, start=1):
            item["rank"] = rank
        # Only analysis summaries are stored in the signed session; uploaded resume files are not retained.
        session["last_results"] = results
        session["last_jd_skills"] = jd_skills
        for error in errors:
            flash(error, "warning")
        return render_template("results.html", results=results, jd_skills=jd_skills)
    return render_template("index.html")

@app.route("/download-csv")
def download_csv():
    results = session.get("last_results", [])
    if not results:
        flash("Analyze resumes before downloading a CSV report.", "error")
        return redirect(url_for("index"))
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Rank", "Candidate Name", "Match Score", "Skill Match", "Text Similarity", "Experience", "Education", "Matched Skills", "Missing Skills", "File Name"])
    for result in results:
        writer.writerow([
            result["rank"], result["candidate_name"], result["score"], result["skill_score"],
            result["similarity_score"], result["experience"], ", ".join(result["education"]),
            ", ".join(result["matched_skills"]), ", ".join(result["missing_skills"]), result["file_name"]
        ])
    memory = io.BytesIO(output.getvalue().encode("utf-8-sig"))
    memory.seek(0)
    return send_file(memory, mimetype="text/csv", as_attachment=True, download_name="resume_screening_results.csv")

@app.errorhandler(RequestEntityTooLarge)
def file_too_large(_error):
    flash("Upload too large. The combined file size must be under 20 MB.", "error")
    return redirect(url_for("index")), 413

@app.get("/health")
def health():
    return {"status": "ok"}, 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
