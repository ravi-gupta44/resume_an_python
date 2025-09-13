import React, { useState, useEffect } from 'react';
import './App.css';

const API_BASE_URL = 'http://localhost:8000';

// Upload Tab Component
const UploadTab = ({ onUploadSuccess }) => {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [analysis, setAnalysis] = useState(null);
  const [error, setError] = useState('');

  const handleFileSelect = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile && selectedFile.type === 'application/pdf') {
      setFile(selectedFile);
      setError('');
    } else {
      setError('Please select a PDF file');
      setFile(null);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a file first');
      return;
    }

    setLoading(true);
    setError('');

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch(`${API_BASE_URL}/upload-resume`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Upload failed: ${response.statusText}`);
      }

      const result = await response.json();
      setAnalysis(result);
      onUploadSuccess();
    } catch (err) {
      setError(`Upload failed: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const resetForm = () => {
    setFile(null);
    setAnalysis(null);
    setError('');
    document.getElementById('file-input').value = '';
  };

  return (
    <div className="upload-tab">
      {!analysis ? (
        <div className="upload-section">
          <div className="upload-card">
            <h2>Upload Your Resume</h2>
            <div className="file-input-container">
              <input
                id="file-input"
                type="file"
                accept=".pdf"
                onChange={handleFileSelect}
                className="file-input"
              />
              <label htmlFor="file-input" className="file-label">
                {file ? file.name : 'Choose PDF file'}
              </label>
            </div>
            
            {error && <div className="error-message">{error}</div>}
            
            <button 
              onClick={handleUpload} 
              disabled={!file || loading}
              className="upload-button"
            >
              {loading ? 'Analyzing...' : 'Upload & Analyze'}
            </button>
          </div>
        </div>
      ) : (
        <div className="analysis-results">
          <div className="results-header">
            <h2>Resume Analysis Results</h2>
            <button onClick={resetForm} className="new-upload-button">
              Upload New Resume
            </button>
          </div>
          <ResumeAnalysis analysis={analysis} />
        </div>
      )}
    </div>
  );
};

// Resume Analysis Display Component
const ResumeAnalysis = ({ analysis }) => {
  const renderSkillsList = (skills, title) => (
    <div className="skills-section">
      <h4>{title}</h4>
      <div className="skills-container">
        {skills.map((skill, index) => (
          <span key={index} className="skill-tag">{skill}</span>
        ))}
      </div>
    </div>
  );

  const renderExperience = (experiences) => (
    <div className="experience-section">
      <h4>Work Experience</h4>
      {experiences.map((exp, index) => (
        <div key={index} className="experience-item">
          <div className="experience-header">
            <h5>{exp.position}</h5>
            <span className="company">{exp.company}</span>
            <span className="duration">{exp.duration}</span>
          </div>
          <p className="experience-description">{exp.description}</p>
        </div>
      ))}
    </div>
  );

  const renderEducation = (education) => (
    <div className="education-section">
      <h4>Education</h4>
      {education.map((edu, index) => (
        <div key={index} className="education-item">
          <h5>{edu.degree}</h5>
          <p>{edu.institution}</p>
          <span className="year">{edu.year}</span>
          {edu.gpa && <span className="gpa">GPA: {edu.gpa}</span>}
        </div>
      ))}
    </div>
  );

  const renderProjects = (projects) => (
    <div className="projects-section">
      <h4>Projects</h4>
      {projects.map((project, index) => (
        <div key={index} className="project-item">
          <h5>{project.name}</h5>
          <p>{project.description}</p>
          <div className="project-technologies">
            {project.technologies.map((tech, techIndex) => (
              <span key={techIndex} className="tech-tag">{tech}</span>
            ))}
          </div>
        </div>
      ))}
    </div>
  );

  return (
    <div className="resume-analysis">
      {/* Personal Information */}
      <section className="personal-info">
        <div className="info-card">
          <h3>Personal Information</h3>
          <div className="info-grid">
            <div className="info-item">
              <strong>Name:</strong> {analysis.name || 'Not found'}
            </div>
            <div className="info-item">
              <strong>Email:</strong> {analysis.email || 'Not found'}
            </div>
            <div className="info-item">
              <strong>Phone:</strong> {analysis.phone || 'Not found'}
            </div>
            <div className="info-item">
              <strong>LinkedIn:</strong> {analysis.linkedin || 'Not found'}
            </div>
            <div className="info-item">
              <strong>GitHub:</strong> {analysis.github || 'Not found'}
            </div>
            <div className="info-item">
              <strong>Website:</strong> {analysis.website || 'Not found'}
            </div>
          </div>
        </div>
      </section>

      {/* Scores */}
      <section className="scores-section">
        <div className="score-card">
          <h4>Resume Rating</h4>
          <div className="score-display">
            <span className="score-number">{analysis.resume_rating}/10</span>
            <div className="score-bar">
              <div 
                className="score-fill" 
                style={{ width: `${analysis.resume_rating * 10}%` }}
              ></div>
            </div>
          </div>
        </div>
        <div className="score-card">
          <h4>ATS Score</h4>
          <div className="score-display">
            <span className="score-number">{analysis.ats_score}/10</span>
            <div className="score-bar">
              <div 
                className="score-fill" 
                style={{ width: `${analysis.ats_score * 10}%` }}
              ></div>
            </div>
          </div>
        </div>
      </section>

      {/* Summary */}
      {analysis.summary && (
        <section className="summary-section">
          <h3>Professional Summary</h3>
          <p className="summary-text">{analysis.summary}</p>
        </section>
      )}

      {/* Skills */}
      <section className="skills-grid">
        {analysis.core_skills.length > 0 && renderSkillsList(analysis.core_skills, "Core Skills")}
        {analysis.technical_skills.length > 0 && renderSkillsList(analysis.technical_skills, "Technical Skills")}
        {analysis.soft_skills.length > 0 && renderSkillsList(analysis.soft_skills, "Soft Skills")}
        {analysis.languages.length > 0 && renderSkillsList(analysis.languages, "Languages")}
        {analysis.certifications.length > 0 && renderSkillsList(analysis.certifications, "Certifications")}
      </section>

      {/* Experience */}
      {analysis.work_experience.length > 0 && renderExperience(analysis.work_experience)}

      {/* Education */}
      {analysis.education.length > 0 && renderEducation(analysis.education)}

      {/* Projects */}
      {analysis.projects.length > 0 && renderProjects(analysis.projects)}

      {/* Achievements */}
      {analysis.achievements.length > 0 && (
        <section className="achievements-section">
          <h4>Achievements</h4>
          <ul className="achievements-list">
            {analysis.achievements.map((achievement, index) => (
              <li key={index}>{achievement}</li>
            ))}
          </ul>
        </section>
      )}

      {/* Analysis & Recommendations */}
      <section className="recommendations">
        <div className="recommendation-card strengths">
          <h4>Strengths</h4>
          <p>{analysis.strengths}</p>
        </div>
        
        <div className="recommendation-card improvements">
          <h4>Areas for Improvement</h4>
          <p>{analysis.improvement_areas}</p>
        </div>
        
        <div className="recommendation-card upskilling">
          <h4>Upskilling Suggestions</h4>
          <p>{analysis.upskill_suggestions}</p>
        </div>
      </section>
    </div>
  );
};

// History Tab Component
const HistoryTab = () => {
  const [resumes, setResumes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedResume, setSelectedResume] = useState(null);
  const [showModal, setShowModal] = useState(false);

  useEffect(() => {
    fetchResumes();
  }, []);

  const fetchResumes = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/resumes`);
      if (response.ok) {
        const data = await response.json();
        setResumes(data);
      }
    } catch (error) {
      console.error('Failed to fetch resumes:', error);
    } finally {
      setLoading(false);
    }
  };

  const showDetails = async (resumeId) => {
    try {
      const response = await fetch(`${API_BASE_URL}/resumes/${resumeId}`);
      if (response.ok) {
        const data = await response.json();
        setSelectedResume(data);
        setShowModal(true);
      }
    } catch (error) {
      console.error('Failed to fetch resume details:', error);
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString();
  };

  if (loading) {
    return <div className="loading">Loading resumes...</div>;
  }

  return (
    <div className="history-tab">
      <h2>Resume History</h2>
      {resumes.length === 0 ? (
        <div className="no-resumes">
          <p>No resumes uploaded yet. Upload your first resume in the Upload tab!</p>
        </div>
      ) : (
        <div className="resumes-table-container">
          <table className="resumes-table">
            <thead>
              <tr>
                <th>File Name</th>
                <th>Name</th>
                <th>Email</th>
                <th>Phone</th>
                <th>Rating</th>
                <th>Upload Date</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {resumes.map((resume) => (
                <tr key={resume.id}>
                  <td>{resume.filename}</td>
                  <td>{resume.name || 'N/A'}</td>
                  <td>{resume.email || 'N/A'}</td>
                  <td>{resume.phone || 'N/A'}</td>
                  <td>
                    <span className="rating-badge">
                      {resume.resume_rating}/10
                    </span>
                  </td>
                  <td>{formatDate(resume.upload_date)}</td>
                  <td>
                    <button 
                      onClick={() => showDetails(resume.id)}
                      className="details-button"
                    >
                      Details
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Modal for showing resume details */}
      {showModal && selectedResume && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>Resume Details</h2>
              <button 
                className="close-button"
                onClick={() => setShowModal(false)}
              >
                ×
              </button>
            </div>
            <div className="modal-body">
              <ResumeAnalysis analysis={selectedResume} />
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

// Main App Component
const App = () => {
  const [activeTab, setActiveTab] = useState('upload');
  const [refreshHistory, setRefreshHistory] = useState(0);

  const handleUploadSuccess = () => {
    setRefreshHistory(prev => prev + 1);
  };

  return (
    <div className="App">
      <header className="app-header">
        <h1>Resume Analyzer</h1>
        <p>AI-powered resume analysis and improvement suggestions</p>
      </header>

      <nav className="tab-navigation">
        <button 
          className={`tab-button ${activeTab === 'upload' ? 'active' : ''}`}
          onClick={() => setActiveTab('upload')}
        >
          Upload Resume
        </button>
        <button 
          className={`tab-button ${activeTab === 'history' ? 'active' : ''}`}
          onClick={() => setActiveTab('history')}
        >
          Resume History
        </button>
      </nav>

      <main className="main-content">
        {activeTab === 'upload' && (
          <UploadTab onUploadSuccess={handleUploadSuccess} />
        )}
        {activeTab === 'history' && (
          <HistoryTab key={refreshHistory} />
        )}
      </main>

      <footer className="app-footer">
        <p>Built with React, FastAPI, and Google Gemini AI</p>
      </footer>
    </div>
  );
};

export default App;