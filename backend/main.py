# backend/app/main.py

from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
import PyPDF2
import io
import re
from typing import List, Dict, Any
import os
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

# -----------------------------
# Database setup (Supabase PostgreSQL)
# -----------------------------
DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# -----------------------------
# Database model
# -----------------------------
class Resume(Base):
    __tablename__ = "resumes"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    name = Column(String, index=True)
    email = Column(String, index=True)
    phone = Column(String, index=True)
    address = Column(Text)
    linkedin = Column(String, index=True)
    github = Column(String, index=True)
    website = Column(String)
    summary = Column(Text)
    core_skills = Column(JSON)
    soft_skills = Column(JSON)
    technical_skills = Column(JSON)
    languages = Column(JSON)
    certifications = Column(JSON)
    work_experience = Column(JSON)
    education = Column(JSON)
    projects = Column(JSON)
    achievements = Column(JSON)
    resume_rating = Column(Float)
    improvement_areas = Column(Text)
    upskill_suggestions = Column(Text)
    strengths = Column(Text)
    ats_score = Column(Float)
    upload_date = Column(DateTime, default=datetime.utcnow)
    raw_text = Column(Text)

# Create tables
try:
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully")
except Exception as e:
    print(f"❌ Error creating database tables: {e}")

# -----------------------------
# Pydantic Schemas
# -----------------------------
class ResumeAnalysis(BaseModel):
    id: int
    filename: str
    name: str
    email: str
    phone: str
    address: str
    linkedin: str
    github: str
    website: str
    summary: str
    core_skills: List[str]
    soft_skills: List[str]
    technical_skills: List[str]
    languages: List[str]
    certifications: List[str]
    work_experience: List[Dict]
    education: List[Dict]
    projects: List[Dict]
    achievements: List[str]
    resume_rating: float
    improvement_areas: str
    upskill_suggestions: str
    strengths: str
    ats_score: float
    upload_date: datetime

class ResumeListItem(BaseModel):
    id: int
    filename: str
    name: str
    email: str
    phone: str
    resume_rating: float
    upload_date: datetime

# -----------------------------
# FastAPI app setup
# -----------------------------
app = FastAPI(title="Resume Analyzer API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# -----------------------------
# Enhanced Resume Parser
# -----------------------------
class ResumeParser:
    def extract_text_from_pdf(self, file_content: bytes) -> str:
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Error reading PDF: {str(e)}")

    def extract_name(self, text: str) -> str:
        # Look for patterns that might indicate a name (usually at the beginning)
        lines = text.split('\n')
        for line in lines[:5]:  # Check first 5 lines
            line = line.strip()
            if line and not any(keyword in line.lower() for keyword in 
                              ['email', 'phone', 'linkedin', 'github', 'http', 'objective', 'summary']):
                # Check if line looks like a name (contains 2-3 words, capitalized properly)
                words = line.split()
                if 2 <= len(words) <= 4 and all(word[0].isupper() for word in words if word):
                    return line
        return "Extracted Name"

    def extract_basic_info(self, text: str) -> Dict[str, Any]:
        info = {}

        # Email
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        info['email'] = emails[0] if emails else ""

        # Phone
        phone_pattern = r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        phones = re.findall(phone_pattern, text)
        if phones:
            # Clean up the phone number
            phone = re.sub(r'[^\d+]', '', phones[0])
            info['phone'] = phone if phone else ""
        else:
            info['phone'] = ""

        # LinkedIn
        linkedin_pattern = r'(https?:\/\/)?(www\.)?linkedin\.com\/(in|company)\/[A-Za-z0-9_-]+\/?'
        linkedin_matches = re.finditer(linkedin_pattern, text, re.IGNORECASE)
        linkedins = [match.group() for match in linkedin_matches]
        info['linkedin'] = linkedins[0] if linkedins else ""

        # GitHub
        github_pattern = r'(https?:\/\/)?(www\.)?github\.com\/[A-Za-z0-9_-]+\/?'
        github_matches = re.finditer(github_pattern, text, re.IGNORECASE)
        githubs = [match.group() for match in github_matches]
        info['github'] = githubs[0] if githubs else ""

        # Website
        website_pattern = r'(https?:\/\/)?(www\.)?[a-zA-Z0-9-]+\.[a-zA-Z]{2,}(\/[^\s]*)?'
        website_matches = re.finditer(website_pattern, text, re.IGNORECASE)
        websites = [match.group() for match in website_matches 
                   if 'linkedin' not in match.group().lower() and 'github' not in match.group().lower()]
        info['website'] = websites[0] if websites else ""

        # Address (simple pattern)
        address_pattern = r'\d+\s+[\w\s]+,?\s*\w+,?\s*[A-Z]{2}\s*\d{5}'
        address_matches = re.findall(address_pattern, text)
        info['address'] = address_matches[0] if address_matches else ""

        return info

    def extract_skills(self, text: str) -> Dict[str, List[str]]:
        # Common skills to look for
        common_core_skills = [
            'python', 'javascript', 'java', 'c++', 'c#', 'php', 'ruby', 'go', 'rust',
            'sql', 'nosql', 'mongodb', 'postgresql', 'mysql', 'redis',
            'html', 'css', 'sass', 'less', 'typescript'
        ]
        
        common_technical_skills = [
            'react', 'angular', 'vue', 'node.js', 'express', 'django', 'flask', 'fastapi',
            'spring', 'laravel', 'rails', 'docker', 'kubernetes', 'aws', 'azure', 'gcp',
            'jenkins', 'git', 'ci/cd', 'terraform', 'ansible'
        ]
        
        common_soft_skills = [
            'communication', 'teamwork', 'leadership', 'problem solving', 'critical thinking',
            'adaptability', 'time management', 'creativity', 'collaboration'
        ]
        
        text_lower = text.lower()
        
        core_skills = []
        technical_skills = []
        soft_skills = []
        
        for skill in common_core_skills:
            if skill in text_lower:
                core_skills.append(skill.title())
                
        for skill in common_technical_skills:
            if skill in text_lower:
                technical_skills.append(skill.title())
                
        for skill in common_soft_skills:
            if skill in text_lower:
                soft_skills.append(skill.title())
        
        return {
            "core_skills": core_skills,
            "technical_skills": technical_skills,
            "soft_skills": soft_skills
        }

    def extract_languages(self, text: str) -> List[str]:
        common_languages = [
            'english', 'hindi', 'spanish', 'french', 'german', 'chinese', 
            'japanese', 'arabic', 'portuguese', 'russian'
        ]
        
        text_lower = text.lower()
        languages = []
        
        for lang in common_languages:
            if lang in text_lower:
                languages.append(lang.title())
                
        return languages

    def extract_summary(self, text: str) -> str:
        # Look for summary/objective section
        lines = text.split('\n')
        summary_keywords = ['summary', 'objective', 'about', 'profile']
        
        for i, line in enumerate(lines):
            line_lower = line.lower().strip()
            if any(keyword in line_lower for keyword in summary_keywords):
                # Get the next few lines as summary
                summary = []
                for j in range(i+1, min(i+6, len(lines))):  # Next 5 lines
                    if lines[j].strip() and not any(keyword in lines[j].lower() for keyword in 
                                                  ['experience', 'education', 'skills', 'projects']):
                        summary.append(lines[j].strip())
                return ' '.join(summary) if summary else "Professional summary from resume"
        
        return "Professional summary from resume"

    def calculate_scores(self, text: str) -> Dict[str, float]:
        # Simple scoring based on content completeness
        score = 5.0  # Base score
        
        # Check for presence of key sections
        text_lower = text.lower()
        sections = ['experience', 'education', 'skills', 'projects']
        for section in sections:
            if section in text_lower:
                score += 0.5
                
        # Check for contact info
        if re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b', text):
            score += 0.5
        if re.search(r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text):
            score += 0.5
            
        # ATS score is slightly lower than resume rating
        ats_score = max(score - 0.7, 0)
        
        return {
            "resume_rating": min(score, 10),
            "ats_score": min(ats_score, 10)
        }

    def analyze_resume(self, text: str) -> Dict[str, Any]:
        name = self.extract_name(text)
        basic_info = self.extract_basic_info(text)
        skills = self.extract_skills(text)
        languages = self.extract_languages(text)
        summary = self.extract_summary(text)
        scores = self.calculate_scores(text)
        
        # Generate feedback
        strengths = []
        if skills['core_skills']:
            strengths.append("Strong technical foundation")
        if skills['soft_skills']:
            strengths.append("Good soft skills")
        if len(skills['technical_skills']) > 3:
            strengths.append("Diverse technical expertise")
            
        improvement_areas = []
        if not skills['core_skills']:
            improvement_areas.append("Highlight core programming skills")
        if not skills['technical_skills']:
            improvement_areas.append("Include more technical frameworks/tools")
        if len(text.split()) < 200:  # Short resume
            improvement_areas.append("Add more details to experiences and projects")
            
        upskill_suggestions = []
        current_skills = set(skill.lower() for skill in skills['core_skills'] + skills['technical_skills'])
        if 'python' in current_skills and 'fastapi' not in current_skills:
            upskill_suggestions.append("Learn FastAPI for Python web development")
        if 'javascript' in current_skills and 'react' not in current_skills:
            upskill_suggestions.append("Learn React for frontend development")
        if not any(db in current_skills for db in ['mongodb', 'postgresql', 'mysql']):
            upskill_suggestions.append("Learn a database technology")
            
        return {
            "name": name,
            "summary": summary,
            "core_skills": skills['core_skills'],
            "soft_skills": skills['soft_skills'],
            "technical_skills": skills['technical_skills'],
            "languages": languages,
            "certifications": [],
            "work_experience": [],
            "education": [],
            "projects": [],
            "achievements": [],
            "resume_rating": scores['resume_rating'],
            "ats_score": scores['ats_score'],
            "strengths": ", ".join(strengths) if strengths else "Good technical skills",
            "improvement_areas": "; ".join(improvement_areas) if improvement_areas else "Add more details",
            "upskill_suggestions": "; ".join(upskill_suggestions) if upskill_suggestions else "Learn new technologies"
        }

parser = ResumeParser()

# -----------------------------
# Routes
# -----------------------------
@app.get("/")
async def root():
    return {"message": "Resume Analyzer API is running!", "database": "Supabase PostgreSQL"}

@app.get("/health")
async def health_check():
    return {"status": "ok", "database": "connected"}

@app.post("/upload-resume", response_model=ResumeAnalysis)
async def upload_resume(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    try:
        content = await file.read()
        text = parser.extract_text_from_pdf(content)
        
        if not text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from PDF")
        
        basic_info = parser.extract_basic_info(text)
        analysis = parser.analyze_resume(text)
        
        resume_data = {
            "filename": file.filename,
            "raw_text": text,
            **basic_info,
            **analysis
        }
        
        defaults = {
            'name': '', 'email': '', 'phone': '', 'address': '', 'linkedin': '',
            'github': '', 'website': '', 'summary': '', 'core_skills': [],
            'soft_skills': [], 'technical_skills': [], 'languages': [],
            'certifications': [], 'work_experience': [], 'education': [],
            'projects': [], 'achievements': [], 'resume_rating': 0.0,
            'improvement_areas': '', 'upskill_suggestions': '', 'strengths': '',
            'ats_score': 0.0
        }
        
        for field, default_value in defaults.items():
            if field not in resume_data:
                resume_data[field] = default_value
        
        db_resume = Resume(**resume_data)
        db.add(db_resume)
        db.commit()
        db.refresh(db_resume)
        
        return ResumeAnalysis(
            id=db_resume.id,
            upload_date=db_resume.upload_date,
            **resume_data
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing resume: {str(e)}")

@app.get("/resumes", response_model=List[ResumeListItem])
async def get_all_resumes(db: Session = Depends(get_db)):
    try:
        resumes = db.query(Resume).order_by(Resume.upload_date.desc()).all()
        return [
            ResumeListItem(
                id=resume.id,
                filename=resume.filename,
                name=resume.name,
                email=resume.email,
                phone=resume.phone,
                resume_rating=resume.resume_rating,
                upload_date=resume.upload_date
            )
            for resume in resumes
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching resumes: {str(e)}")

@app.get("/resumes/{resume_id}", response_model=ResumeAnalysis)
async def get_resume_details(resume_id: int, db: Session = Depends(get_db)):
    try:
        resume = db.query(Resume).filter(Resume.id == resume_id).first()
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        return ResumeAnalysis(
            id=resume.id,
            filename=resume.filename,
            name=resume.name,
            email=resume.email,
            phone=resume.phone,
            address=resume.address,
            linkedin=resume.linkedin,
            github=resume.github,
            website=resume.website,
            summary=resume.summary,
            core_skills=resume.core_skills or [],
            soft_skills=resume.soft_skills or [],
            technical_skills=resume.technical_skills or [],
            languages=resume.languages or [],
            certifications=resume.certifications or [],
            work_experience=resume.work_experience or [],
            education=resume.education or [],
            projects=resume.projects or [],
            achievements=resume.achievements or [],
            resume_rating=resume.resume_rating,
            improvement_areas=resume.improvement_areas,
            upskill_suggestions=resume.upskill_suggestions,
            strengths=resume.strengths,
            ats_score=resume.ats_score,
            upload_date=resume.upload_date
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching resume details: {str(e)}")

# -----------------------------
# Run server
# -----------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)