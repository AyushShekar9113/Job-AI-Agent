# AI Job Application Assistant

A production-ready AI-powered job application assistant that automatically finds, ranks, and helps you apply for jobs using multi-agent AI architecture.

## 🚀 Quick Start

### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
copy .env.example .env
# Edit .env with your credentials
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## 📚 Documentation

- [Backend README](backend/README.md) - Backend setup and API documentation
- [Frontend README](frontend/README.md) - Frontend setup and features
- [Implementation Plan](C:\Users\AYUSH M.C\.gemini\antigravity\brain\ae75cda1-fd71-402a-9a10-c03d23f5b616\implementation_plan.md) - Architecture and design
- [Project Walkthrough](C:\Users\AYUSH M.C\.gemini\antigravity\brain\ae75cda1-fd71-402a-9a10-c03d23f5b616\walkthrough.md) - Complete feature overview

## ✨ Features

- 🤖 **5 AI Agents** for job discovery, resume parsing, matching, cover letters, and analytics
- 🎯 **Smart Job Matching** with 0-100 compatibility scores
- ✍️ **AI Cover Letters** personalized to each job
- 📊 **Weekly Analytics** with AI-generated insights
- 🔄 **Automated Job Discovery** from multiple sources
- 📱 **Modern UI** with React + Tailwind CSS

## 🏗️ Tech Stack

**Backend:** Python, FastAPI, MongoDB, Groq LLM, FAISS, SentenceTransformers

**Frontend:** React, Vite, Tailwind CSS, React Router, Axios

## 📦 Project Structure

```
AI Agent/
├── backend/          # FastAPI backend with AI agents
└── frontend/         # React frontend
```

## 🔑 Environment Variables

Create `.env` in backend directory:

```env
MONGODB_URL=mongodb://localhost:27017
GROQ_API_KEY=your-groq-api-key
JWT_SECRET_KEY=your-secret-key
```

## 📖 Usage

1. **Register** an account
2. **Upload** your resume
3. **Set** job preferences
4. **Browse** AI-ranked jobs
5. **Generate** cover letters
6. **Track** applications
7. **View** analytics

## 🎯 API Endpoints

- Authentication: `/auth/register`, `/auth/login`
- Jobs: `/jobs`, `/jobs/refresh`
- Applications: `/applications`, `/applications/{id}/cover-letter`
- Resumes: `/resumes/upload`
- Analytics: `/analytics/weekly`

Full API docs: http://localhost:8000/docs

## 🤝 Contributing

This is a complete production-ready application. Feel free to extend it with:
- More job sources
- Email notifications
- Interview prep features
- Mobile app

## 📄 License

MIT License

## 🙏 Acknowledgments

Built with Groq LLM, FastAPI, React, and modern AI technologies.
