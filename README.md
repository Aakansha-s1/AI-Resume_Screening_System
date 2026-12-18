# AI Resume Screening System

A Flask-based educational resume screening application. Paste a job description, upload multiple PDF/DOCX/TXT resumes, compare detected skills and basic text similarity, rank candidates, and export a CSV report.

## Features

- Multiple resume uploads (PDF, DOCX and TXT)
- Text extraction from text-based PDF, DOCX and TXT files
- Predefined skill detection and matched/missing skill lists
- Transparent weighted score: 70% skill match + 30% basic text cosine similarity
- Candidate ranking and CSV export
- Responsive dark-theme interface
- Uploaded resume files are processed in memory and are not stored as uploaded files

## Run on Windows

1. Install Python 3.10 or newer and select **Add Python to PATH** during installation.
2. Download this repository as a ZIP and extract it.
3. Open the extracted project folder (the one containing `app.py`, `templates`, `static`, and `requirements.txt`).
4. Double-click `START_PROJECT.bat`.
5. Wait for package installation and the server startup message.
6. Open **http://150.50.1.39:5000/** in your browser. This local address works on the same Windows computer while the Flask server is running.
7. Keep the terminal window open while using the app. Press Ctrl+C to stop it.

> Note: `http://150.50.1.39:5000/` is not a guaranteed public/live link. It will only work if a server is running at that address, listening on port 5000, and network/firewall settings allow access. For public access, deploy the app to a hosting service such as Render and use the URL provided by that service.

### Run manually

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# Windows CMD: .venv\\Scripts\\activate.bat
python -m pip install -r requirements.txt
python app.py
```

## Deploy publicly on Render

1. Push this project folder to a GitHub repository. The repository root must contain `app.py`, `requirements.txt`, `render.yaml`, `templates/`, and `static/` (do not upload `.venv`, real resumes, or private applicant data).
2. Sign in to Render and choose **New → Blueprint** (or create a Web Service connected to the GitHub repository).
3. Select the repository containing `render.yaml`. Render will install dependencies and start Gunicorn using the included configuration.
4. Wait for deployment to finish, then open the public `onrender.com` URL shown by Render.

The `render.yaml` generates a `SECRET_KEY` for the deployed service. Do not publish real applicant resumes or confidential personal data in a public demo.

## How the score works

- **Skill match (70%)**: percentage of detected job-description skills also found in the resume.
- **Text similarity (30%)**: cosine similarity over simple word and adjacent-word frequency vectors.
- **Final score**: `0.70 × skill match + 0.30 × text similarity`.

This is a transparent educational baseline, not a trained or validated AI hiring model. Skills come from a small predefined vocabulary; experience and education are simple keyword/pattern checks. Scanned/image-only PDFs are not OCR processed. Resume wording and formatting can affect results.

## Responsible use and privacy

Use this project only as a human decision-support demonstration. Never automatically reject or select applicants based on the score. Review original resumes and apply fair, job-related criteria. Uploaded resume files are not written to disk by this version; the application keeps only result summaries in the browser session for CSV export. Do not use real sensitive applicant data in a public demo.

## Technologies

Python, Flask, Jinja2, PyPDF, python-docx, HTML, CSS, Gunicorn.
