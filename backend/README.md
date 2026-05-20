# AI Job Application Assistant - Backend

Production-ready AI-powered Job Application Assistant backend built with FastAPI, MongoDB, and Groq LLM.

## Features

- 🤖 **Multi-Agent AI Architecture** with 5 specialized agents
- 🔐 **JWT Authentication** with secure password hashing
- 📄 **Resume Parsing** from PDF/DOCX files
- 🎯 **Semantic Job Matching** using vector embeddings
- ✍️ **AI Cover Letter Generation** with Groq LLM
- 📊 **Weekly Analytics & Insights**
- 🔄 **Automated Job Discovery** with scheduler
- 🌐 **RESTful API** with OpenAPI documentation

## Tech Stack

- **Framework**: FastAPI
- **Database**: MongoDB (Motor async driver)
- **AI/LLM**: Groq API (llama3-70b, mixtral-8x7b)
- **Embeddings**: SentenceTransformers
- **Vector Search**: FAISS
- **Scheduling**: APScheduler
- **Authentication**: JWT (python-jose)
- **Resume Parsing**: PyPDF2, python-docx, spaCy

## Project Structure

```
backend/
├── app/
│   ├── agents/              # AI Agents
│   │   ├── base_agent.py
│   │   ├── job_discovery_agent.py
│   │   ├── resume_parser_agent.py
│   │   ├── matching_agent.py
│   │   ├── cover_letter_agent.py
│   │   └── tracker_agent.py
│   ├── models/              # Pydantic models
│   ├── routes/              # API endpoints
│   ├── services/            # Business logic
│   │   ├── groq_service.py
│   │   ├── vector_service.py
│   │   ├── scraper_service.py
│   │   └── scheduler_service.py
│   ├── utils/               # Utilities
│   ├── middleware/          # Custom middleware
│   ├── config.py            # Configuration
│   ├── database.py          # MongoDB connection
│   └── main.py              # FastAPI app
├── uploads/                 # Resume storage
├── logs/                    # Application logs
├── requirements.txt
├── .env.example
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.10+
- MongoDB (local or Atlas)
- Groq API key ([Get one here](https://console.groq.com))

### Installation

1. **Clone the repository** (if not already done)

2. **Navigate to backend directory**
   ```bash
   cd backend
   ```

3. **Create virtual environment**
   ```bash
   python -m venv venv
   ```

4. **Activate virtual environment**
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

5. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

6. **Download spaCy model**
   ```bash
   python -m spacy download en_core_web_sm
   ```

7. **Configure environment variables**
   ```bash
   copy .env.example .env
   ```
   
   Edit `.env` and set:
   - `MONGODB_URL` - Your MongoDB connection string
   - `GROQ_API_KEY` - Your Groq API key
   - `JWT_SECRET_KEY` - A secure random string

8. **Create required directories**
   ```bash
   mkdir uploads logs
   ```

### Running the Application

1. **Start MongoDB** (if running locally)
   ```bash
   mongod
   ```

2. **Run the FastAPI server**
   ```bash
   uvicorn app.main:app --reload
   ```

3. **Access the API**
   - API: http://localhost:8000
   - Interactive docs: http://localhost:8000/docs
   - Alternative docs: http://localhost:8000/redoc

## API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login and get JWT token
- `GET /auth/me` - Get current user info

### Users
- `GET /users/preferences` - Get job preferences
- `PUT /users/preferences` - Update preferences
- `GET /users/profile` - Get user profile

### Resumes
- `POST /resumes/upload` - Upload and parse resume
- `GET /resumes` - Get all resumes
- `GET /resumes/{id}` - Get specific resume
- `DELETE /resumes/{id}` - Delete resume

### Jobs
- `GET /jobs` - Get ranked jobs with match scores
- `GET /jobs/{id}` - Get job details
- `POST /jobs/refresh` - Trigger job discovery

### Applications
- `POST /applications` - Save job application
- `GET /applications` - Get all applications
- `PATCH /applications/{id}` - Update application status
- `POST /applications/{id}/cover-letter` - Generate cover letter
- `GET /applications/stats` - Get application statistics

### Analytics
- `GET /analytics/weekly` - Get weekly analytics
- `POST /analytics/generate` - Generate current week analytics

## AI Agents

### 1. Job Discovery Agent
- Scrapes jobs from Greenhouse, Lever, and career pages
- Filters by user preferences
- Generates embeddings for semantic search
- Runs on scheduled basis (every 6 hours)

### 2. Resume Parser Agent
- Extracts text from PDF/DOCX files
- Uses Groq LLM for structured parsing
- Extracts skills, experience, education, projects
- Generates resume embedding

### 3. Matching Agent
- Calculates semantic similarity (resume vs job)
- Uses Groq LLM for detailed analysis
- Generates match score (0-100)
- Provides explanation and gap analysis

### 4. Cover Letter Agent
- Generates personalized cover letters
- Uses Groq llama3-70b model
- Tailored to job and company
- Professional and concise (250-300 words)

### 5. Tracker Agent
- Tracks application status changes
- Generates weekly analytics
- Identifies skill gaps
- Provides AI-generated insights

## Configuration

Key environment variables in `.env`:

```env
# MongoDB
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB_NAME=job_assistant

# JWT
JWT_SECRET_KEY=your-secret-key-here
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Groq API
GROQ_API_KEY=your-groq-api-key

# Models
GROQ_REASONING_MODEL=llama3-70b-8192
GROQ_FAST_MODEL=mixtral-8x7b-32768

# Scheduler
JOB_DISCOVERY_INTERVAL_HOURS=6
```

## Development

### Running Tests
```bash
pytest tests/ -v
```

### Code Formatting
```bash
black app/
```

### Type Checking
```bash
mypy app/
```

## Production Deployment

1. Set `DEBUG=False` in `.env`
2. Use production MongoDB instance
3. Set strong `JWT_SECRET_KEY`
4. Use HTTPS
5. Set up proper CORS origins
6. Use production WSGI server (Gunicorn + Uvicorn)

```bash
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

## Troubleshooting

### MongoDB Connection Issues
- Ensure MongoDB is running
- Check connection string in `.env`
- Verify network access (for Atlas)

### Groq API Errors
- Verify API key is correct
- Check rate limits
- Ensure internet connectivity

### Resume Parsing Fails
- Verify file is PDF or DOCX
- Check file size (< 10MB)
- Ensure spaCy model is installed

## License

MIT License

## Support

For issues and questions, please open an issue on GitHub.
