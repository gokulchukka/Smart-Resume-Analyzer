from io import BytesIO
from pathlib import Path
import sys

import fitz
import pytest
from docx import Document

# Ensure backend directory is importable
BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import create_app  # noqa: E402
from app.config import TestingConfig  # noqa: E402


SAMPLE_RESUME_TEXT = """Alex Morgan
alex.morgan@example.com | +1 (555) 234-5678 | github.com/alexmorgan | linkedin.com/in/alexmorgan

Professional Summary
Full-stack Software Engineer with 3+ years of experience building scalable Python, Flask, and React web applications.

Technical Skills
Languages: Python, JavaScript, TypeScript, SQL
Frameworks: Flask, React, Tailwind CSS, Node.js
Databases & Cloud: PostgreSQL, SQLite, SQLAlchemy, Docker, Git, AWS
Soft Skills: Communication, Teamwork, Problem Solving, Leadership

Work Experience
Software Engineer — CloudScale Labs (2023 - Present)
- Engineered REST APIs in Python and Flask serving 50,000+ daily requests, reducing latency by 32%.
- Built interactive analytics dashboards using React and TypeScript, improving task completion speed by 25%.
- Automated CI/CD test pipelines with Pytest and Docker.

Projects
Smart Task Tracker
- Designed and deployed a containerized task platform using PostgreSQL, SQLAlchemy, and REST APIs.

Education
B.S. in Computer Science — State University (2022)

Certifications
AWS Certified Cloud Practitioner

Achievements
1st Place Winner — Annual University FinTech Hackathon (2022)
"""

SAMPLE_JOB_DESCRIPTION = """We are hiring a Full-Stack Software Engineer to build modern SaaS products.
Required Qualifications:
- 2+ years of experience with Python, Flask, or Django building REST APIs.
- Strong frontend experience in React, TypeScript, and Tailwind CSS.
- Experience with PostgreSQL, SQLAlchemy, Git, and automated testing (Pytest).
- Strong problem solving and communication skills.

Preferred / Nice to Have:
- Experience with Kubernetes, Redis, and GraphQL.
"""


def build_pdf_bytes(text: str) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    y = 40
    for line in text.split("\n"):
        page.insert_text((40, y), line, fontsize=10)
        y += 14
        if y > 750:
            page = doc.new_page()
            y = 40
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def build_docx_bytes(text: str) -> bytes:
    doc = Document()
    for line in text.split("\n"):
        if line.strip():
            doc.add_paragraph(line)
    buf = BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.read()


@pytest.fixture()
def app():
    application = create_app(TestingConfig)
    yield application


@pytest.fixture()
def client(app):
    return app.test_client()
