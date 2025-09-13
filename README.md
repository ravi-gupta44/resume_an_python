Resume Analyzer 📄
A comprehensive AI-powered resume analysis application that extracts information from PDF resumes, provides detailed analysis, and suggests improvements using Google Gemini AI.
Features ✨

PDF Resume Upload: Support for PDF resume uploads
AI-Powered Analysis: Uses Google Gemini Pro to analyze resumes
Comprehensive Data Extraction: Extracts personal info, skills, experience, education, projects, and more
Smart Recommendations: Provides improvement suggestions and upskilling recommendations
ATS Scoring: Evaluates resume compatibility with Applicant Tracking Systems
Resume History: View all previously analyzed resumes
Modern UI: Clean, responsive React frontend

Tech Stack 🛠️

Frontend: React 18, CSS3
Backend: FastAPI (Python)
Database: SQLite
AI: Google Gemini Pro API with LangChain
PDF Processing: PyPDF2
ORM: SQLAlchemy

Project Structure 📁
resume-analyzer/
├── backend/
│ ├── main.py # FastAPI application
│ ├── requirements.txt # Python dependencies
│ └── .env # Environment variables
├── frontend/
│ ├── src/
│ │ ├── App.js # Main React component
│ │ ├── App.css # Styling
│ │ └── index.js # React entry point
│ ├── public/
│ │ └── index.html # HTML template
│ └── package.json # Node dependencies
├── sample_data/ # Sample resumes for testing
└── README.md
Backend Setup

Clone the repository

bash git clone <repository-url>
cd resume-analyzer

Set up Python virtual environment

bash cd backend
python -m venv venv

# On Windows

venv\Scripts\activate

# On macOS/Linux

source venv/bin/activate

Install Python dependencies

bash pip install -r requirements.txt

Configure environment variables

bash cp .env.template .env

# Edit .env and add your Gemini API key

Get Gemini API Key

Visit Google AI Studio
Create an API key
Add it to your .env file:

     GEMINI_API_KEY=your_actual_api_key_here

Run the backend server

bash python main.py
The API will be available at http://localhost:8000
Frontend Setup

Navigate to frontend directory

bash cd frontend

Install Node dependencies

bash npm install

Start the development server

bash npm start
The frontend will be available at http://localhost:3000
