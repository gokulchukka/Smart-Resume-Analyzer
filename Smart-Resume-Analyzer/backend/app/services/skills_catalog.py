"""
Configurable skills dictionary and synonym mapping for technical and soft skills.
"""

import json
import os
from pathlib import Path

# Canonical skill -> {category, aliases}
DEFAULT_SKILLS_CATALOG: dict[str, dict] = {
    # Programming Languages
    "Python": {"category": "Programming Languages", "aliases": ["py", "python3", "python 3"]},
    "JavaScript": {"category": "Programming Languages", "aliases": ["js", "es6", "es2015", "ecmascript"]},
    "TypeScript": {"category": "Programming Languages", "aliases": ["ts"]},
    "Java": {"category": "Programming Languages", "aliases": ["core java", "java se", "java ee"]},
    "C++": {"category": "Programming Languages", "aliases": ["cpp", "c plus plus"]},
    "C#": {"category": "Programming Languages", "aliases": ["csharp", "c sharp", ".net core"]},
    "C": {"category": "Programming Languages", "aliases": ["c language"]},
    "Go": {"category": "Programming Languages", "aliases": ["golang"]},
    "Rust": {"category": "Programming Languages", "aliases": ["rustlang"]},
    "SQL": {"category": "Programming Languages", "aliases": ["structured query language", "t-sql", "pl/sql"]},
    "R": {"category": "Programming Languages", "aliases": ["r programming", "rstudio"]},
    "PHP": {"category": "Programming Languages", "aliases": ["php7", "php8"]},
    "Ruby": {"category": "Programming Languages", "aliases": ["ruby on rails"]},
    "Kotlin": {"category": "Programming Languages", "aliases": []},
    "Swift": {"category": "Programming Languages", "aliases": []},
    "Scala": {"category": "Programming Languages", "aliases": []},
    "Bash": {"category": "Programming Languages", "aliases": ["shell scripting", "bash scripting", "shell"]},

    # Frontend Technologies
    "React": {"category": "Frontend", "aliases": ["reactjs", "react.js", "react js"]},
    "Next.js": {"category": "Frontend", "aliases": ["nextjs", "next js"]},
    "Vue.js": {"category": "Frontend", "aliases": ["vue", "vuejs", "vue js"]},
    "Angular": {"category": "Frontend", "aliases": ["angularjs", "angular.js"]},
    "HTML5": {"category": "Frontend", "aliases": ["html", "html5/css3"]},
    "CSS3": {"category": "Frontend", "aliases": ["css", "scss", "sass", "less"]},
    "Tailwind CSS": {"category": "Frontend", "aliases": ["tailwind", "tailwindcss"]},
    "Bootstrap": {"category": "Frontend", "aliases": []},
    "Redux": {"category": "Frontend", "aliases": ["redux toolkit", "rtk"]},
    "Vite": {"category": "Frontend", "aliases": ["vitejs"]},
    "Webpack": {"category": "Frontend", "aliases": []},
    "Responsive Design": {"category": "Frontend", "aliases": ["responsive web design", "mobile-first"]},

    # Backend & APIs
    "Flask": {"category": "Backend & APIs", "aliases": ["flask api", "flask rest"]},
    "Django": {"category": "Backend & APIs", "aliases": ["django rest framework", "drf"]},
    "FastAPI": {"category": "Backend & APIs", "aliases": ["fast api"]},
    "Node.js": {"category": "Backend & APIs", "aliases": ["nodejs", "node js", "node"]},
    "Express.js": {"category": "Backend & APIs", "aliases": ["express", "expressjs"]},
    "Spring Boot": {"category": "Backend & APIs", "aliases": ["spring", "spring framework"]},
    "REST APIs": {"category": "Backend & APIs", "aliases": ["rest", "restful", "rest api", "restful api", "restful apis"]},
    "GraphQL": {"category": "Backend & APIs", "aliases": ["apollo graphql"]},
    "Microservices": {"category": "Backend & APIs", "aliases": ["microservice architecture"]},
    "Authentication": {"category": "Backend & APIs", "aliases": ["oauth", "oauth2", "jwt", "rbac", "sso"]},

    # Databases & ORM
    "PostgreSQL": {"category": "Databases", "aliases": ["postgres", "psql"]},
    "MySQL": {"category": "Databases", "aliases": ["mariadb"]},
    "SQLite": {"category": "Databases", "aliases": []},
    "MongoDB": {"category": "Databases", "aliases": ["mongo", "mongoose"]},
    "Redis": {"category": "Databases", "aliases": []},
    "Elasticsearch": {"category": "Databases", "aliases": ["elastic search"]},
    "SQLAlchemy": {"category": "Databases", "aliases": ["flask-sqlalchemy"]},
    "Database Design": {"category": "Databases", "aliases": ["schema design", "data modeling", "normalization"]},

    # Cloud & DevOps
    "AWS": {"category": "Cloud & DevOps", "aliases": ["amazon web services", "ec2", "s3", "aws lambda"]},
    "Azure": {"category": "Cloud & DevOps", "aliases": ["microsoft azure"]},
    "Google Cloud": {"category": "Cloud & DevOps", "aliases": ["gcp", "google cloud platform"]},
    "Docker": {"category": "Cloud & DevOps", "aliases": ["containerization", "containers"]},
    "Kubernetes": {"category": "Cloud & DevOps", "aliases": ["k8s"]},
    "CI/CD": {"category": "Cloud & DevOps", "aliases": ["cicd", "github actions", "jenkins", "gitlab ci"]},
    "Terraform": {"category": "Cloud & DevOps", "aliases": ["infrastructure as code", "iac"]},
    "Linux": {"category": "Cloud & DevOps", "aliases": ["ubuntu", "unix"]},
    "Nginx": {"category": "Cloud & DevOps", "aliases": []},
    "Git": {"category": "Cloud & DevOps", "aliases": ["github", "gitlab", "bitbucket", "version control"]},

    # Data Science, AI & NLP
    "Machine Learning": {"category": "Data & AI", "aliases": ["ml", "supervised learning", "unsupervised learning"]},
    "Deep Learning": {"category": "Data & AI", "aliases": ["dl", "neural networks"]},
    "Natural Language Processing": {"category": "Data & AI", "aliases": ["nlp", "text mining", "text classification"]},
    "spaCy": {"category": "Data & AI", "aliases": ["spacy"]},
    "NLTK": {"category": "Data & AI", "aliases": []},
    "Scikit-learn": {"category": "Data & AI", "aliases": ["sklearn", "scikit learn"]},
    "TensorFlow": {"category": "Data & AI", "aliases": ["tf", "keras"]},
    "PyTorch": {"category": "Data & AI", "aliases": ["torch"]},
    "Pandas": {"category": "Data & AI", "aliases": []},
    "NumPy": {"category": "Data & AI", "aliases": ["numpy"]},
    "Data Visualization": {"category": "Data & AI", "aliases": ["matplotlib", "seaborn", "recharts", "plotly", "tableau", "power bi"]},
    "LLMs": {"category": "Data & AI", "aliases": ["large language models", "generative ai", "genai", "rag", "prompt engineering"]},
    "Data Analysis": {"category": "Data & AI", "aliases": ["exploratory data analysis", "eda", "analytics"]},

    # Testing & Quality
    "Pytest": {"category": "Testing & QA", "aliases": ["py.test"]},
    "Unit Testing": {"category": "Testing & QA", "aliases": ["unittest", "jest", "vitest", "mocha", "junit"]},
    "Integration Testing": {"category": "Testing & QA", "aliases": ["api testing", "e2e testing", "end-to-end testing"]},
    "Test Automation": {"category": "Testing & QA", "aliases": ["selenium", "playwright", "cypress"]},
    "Debugging": {"category": "Testing & QA", "aliases": ["troubleshooting", "root cause analysis"]},

    # Architecture & Practices
    "System Design": {"category": "Architecture & Practices", "aliases": ["software architecture", "distributed systems"]},
    "Object-Oriented Programming": {"category": "Architecture & Practices", "aliases": ["oop", "oops", "design patterns"]},
    "Agile": {"category": "Architecture & Practices", "aliases": ["scrum", "kanban", "sprint planning"]},
    "UI/UX Design": {"category": "Architecture & Practices", "aliases": ["ux", "ui/ux", "figma", "wireframing", "accessibility"]},
    "Security": {"category": "Architecture & Practices", "aliases": ["application security", "owasp", "cybersecurity", "input validation"]},

    # Soft Skills
    "Communication": {"category": "Soft Skills", "aliases": ["written communication", "verbal communication", "presentation skills"]},
    "Leadership": {"category": "Soft Skills", "aliases": ["team lead", "mentoring", "mentorship"]},
    "Problem Solving": {"category": "Soft Skills", "aliases": ["problem-solving", "analytical thinking", "critical thinking"]},
    "Teamwork": {"category": "Soft Skills", "aliases": ["collaboration", "cross-functional collaboration", "cross functional"]},
    "Time Management": {"category": "Soft Skills", "aliases": ["prioritization", "deadline management"]},
    "Project Management": {"category": "Soft Skills", "aliases": ["stakeholder management", "project coordination"]},
    "Adaptability": {"category": "Soft Skills", "aliases": ["fast learner", "continuous learning"]},
}


def load_skills_catalog() -> dict[str, dict]:
    """
    Return the skills catalog, optionally merged with an external JSON file
    specified by SKILLS_CATALOG_PATH.
    """
    catalog = {k: dict(v) for k, v in DEFAULT_SKILLS_CATALOG.items()}
    custom_path = os.environ.get("SKILLS_CATALOG_PATH", "").strip()
    if custom_path:
        path = Path(custom_path)
        if path.is_file():
            with open(path, "r", encoding="utf-8") as f:
                custom_entries = json.load(f)
            if isinstance(custom_entries, dict):
                for skill_name, meta in custom_entries.items():
                    if isinstance(meta, dict) and "category" in meta:
                        catalog[skill_name] = {
                            "category": meta["category"],
                            "aliases": meta.get("aliases", []),
                        }
    return catalog
