"""Prompt templates for AI agents"""


# Resume Parsing Prompt
RESUME_PARSING_PROMPT = """You are an expert resume parser. Extract structured information from the following resume text.

Resume Text:
{resume_text}

Extract and return the following information in JSON format:
{{
  "skills": ["skill1", "skill2", ...],
  "experience": [
    {{
      "title": "Job Title",
      "company": "Company Name",
      "duration": "Start - End",
      "description": "Brief description"
    }}
  ],
  "education": [
    {{
      "degree": "Degree Name",
      "institution": "University/College",
      "year": "Graduation Year"
    }}
  ],
  "projects": ["project1", "project2", ...],
  "keywords": ["keyword1", "keyword2", ...]
}}

Focus on technical skills, relevant experience, and key achievements. Be thorough and accurate."""


# Job Matching Prompt
JOB_MATCHING_PROMPT = """You are an expert career advisor. Analyze how well this candidate matches the job posting.

Candidate Resume Summary:
Skills: {skills}
Experience: {experience}
Education: {education}

Job Posting:
Title: {job_title}
Company: {company}
Description: {job_description}
Requirements: {requirements}

Provide:
1. A match score from 0-100 (where 100 is perfect match)
2. A clear explanation of why this is a good or poor match
3. Highlight matching skills and experience
4. Note any gaps or missing requirements

Return your analysis in JSON format:
{{
  "match_score": 85,
  "explanation": "Detailed explanation here...",
  "matching_points": ["point1", "point2", ...],
  "gaps": ["gap1", "gap2", ...]
}}"""


# Cover Letter Generation Prompt
COVER_LETTER_PROMPT = """You are a professional cover letter writer. Create a compelling, personalized cover letter for this job application.

Candidate Information:
Name: {candidate_name}
Skills: {skills}
Experience: {experience}
Education: {education}

Job Information:
Title: {job_title}
Company: {company}
Description: {job_description}

Requirements:
- Keep it concise (250-300 words)
- Professional and enthusiastic tone
- Highlight relevant skills and experience
- Show genuine interest in the company
- Include a strong opening and closing
- Do NOT use generic templates
- Make it specific to this role and company

Write the cover letter now:"""


# Weekly Insights Prompt
WEEKLY_INSIGHTS_PROMPT = """You are a career analytics expert. Generate weekly insights for this job seeker.

Weekly Data:
- Jobs Discovered: {jobs_discovered}
- Applications Sent: {applications_sent}
- Interviews Scheduled: {interviews_scheduled}
- Average Match Score: {avg_match_score}
- Top Skills Matched: {top_skills}
- Skill Gaps Identified: {skill_gaps}

Application History:
{application_history}

Provide:
1. Summary of the week's activity
2. Trends and patterns
3. Actionable recommendations
4. Skills to focus on
5. Encouragement and motivation

Keep it concise (150-200 words), actionable, and positive. Format as a friendly but professional message."""


# Job Description Summarization Prompt
JOB_SUMMARY_PROMPT = """Summarize this job posting in 2-3 sentences, highlighting the key responsibilities and requirements.

Job Description:
{job_description}

Summary:"""


# Skill Gap Analysis Prompt
SKILL_GAP_ANALYSIS_PROMPT = """Analyze the skill gaps for this candidate based on their recent job applications.

Candidate Skills: {candidate_skills}

Jobs Applied To:
{jobs_list}

Identify:
1. Skills that appear frequently in job postings but are missing from the candidate's profile
2. Rate each skill gap by importance (high/medium/low)
3. Suggest learning resources or actions

Return as JSON:
{{
  "skill_gaps": [
    {{
      "skill": "Skill Name",
      "frequency": 5,
      "importance": "high",
      "suggestion": "How to learn this skill"
    }}
  ]
}}"""
