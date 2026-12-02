from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from app.models.analysis import AnalysisRecommendation, ResumeAnalysis  # noqa: E402, F401
