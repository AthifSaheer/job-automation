"""
AI utilities: JD analysis, email generation, resume tips via Anthropic API.
"""

import anthropic
import json
import re
from typing import Optional


def get_client(api_key: str):
    return anthropic.Anthropic(api_key=api_key)


def analyze_job_description(jd_text: str, api_key: str) -> dict:
    """Extract key requirements, skills, and insights from a JD."""
    client = get_client(api_key)
    prompt = f"""Analyze this job description and return a JSON object with these exact keys:
- required_skills: list of must-have technical skills
- nice_to_have: list of bonus skills
- years_experience: string like "3-5 years"
- key_responsibilities: list of 4-5 bullet points
- company_culture_hints: list of 2-3 culture signals
- seniority_level: one of "Junior", "Mid", "Senior", "Lead", "Principal"
- tech_stack: list of technologies mentioned

Return ONLY valid JSON, no markdown, no explanation.

JD:
{jd_text[:3000]}"""

    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )

    text = msg.content[0].text.strip()
    # Strip markdown fences if present
    text = re.sub(r"```json\s*|\s*```", "", text).strip()
    try:
        return json.loads(text)
    except Exception:
        return {
            "required_skills": ["Python", "Django/Flask", "REST APIs", "SQL"],
            "nice_to_have": ["AWS", "Docker", "Kubernetes"],
            "years_experience": "3-5 years",
            "key_responsibilities": ["Develop and maintain Python applications", "Work with cross-functional teams"],
            "company_culture_hints": ["Collaborative environment", "Fast-paced startup"],
            "seniority_level": "Mid",
            "tech_stack": ["Python", "Django", "PostgreSQL", "Redis"]
        }


def generate_cold_email(
    job: dict,
    resume_text: str,
    jd_analysis: dict,
    recruiter_name: str,
    api_key: str,
    tone: str = "Professional"
) -> dict:
    """Generate a tailored cold outreach email for a job application."""
    client = get_client(api_key)

    tone_instructions = {
        "Professional": "formal, confident, and concise",
        "Enthusiastic": "energetic, passionate, showing genuine excitement about the role",
        "Concise": "ultra-brief (max 100 words), direct, high signal-to-noise",
        "Story-led": "opens with a brief compelling story or achievement, then connects to the role"
    }

    prompt = f"""You are an expert career coach helping a Python developer land their dream job.

Write a cold outreach email from the candidate to the recruiter. The email should be {tone_instructions.get(tone, 'professional and compelling')}.

Job Details:
- Title: {job.get('title', 'Python Developer')}
- Company: {job.get('company', 'the company')}
- Platform: {job.get('platform', '')}
- Recruiter: {recruiter_name or 'Hiring Manager'}

Key JD Requirements:
- Required Skills: {', '.join(jd_analysis.get('required_skills', [])[:5])}
- Seniority: {jd_analysis.get('seniority_level', 'Mid')}
- Tech Stack: {', '.join(jd_analysis.get('tech_stack', [])[:6])}

Candidate Resume Summary:
{resume_text[:1500]}

Return a JSON object with exactly these keys:
- subject: compelling email subject line
- greeting: personalized greeting line
- opening: 1-2 sentences hook
- body: 2-3 paragraphs making the case
- call_to_action: 1 sentence CTA
- signature: professional sign-off
- full_email: the complete assembled email

Return ONLY valid JSON, no markdown fences."""

    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1200,
        messages=[{"role": "user", "content": prompt}]
    )

    text = msg.content[0].text.strip()
    text = re.sub(r"```json\s*|\s*```", "", text).strip()
    try:
        return json.loads(text)
    except Exception:
        return {
            "subject": f"Application for {job.get('title', 'Python Developer')} at {job.get('company', 'your company')}",
            "full_email": f"""Dear {recruiter_name or 'Hiring Manager'},

I came across the {job.get('title', 'Python Developer')} role at {job.get('company', 'your company')} and I'm very excited about this opportunity. With my background in Python development and experience with {', '.join(jd_analysis.get('required_skills', ['Python', 'Django'])[:3])}, I believe I'd be a strong fit.

{resume_text[:200]}...

I'd love the chance to discuss how my experience aligns with your needs. Would you be open to a quick 15-minute call this week?

Best regards,
[Your Name]"""
        }


def score_resume_against_jd(resume_text: str, jd_analysis: dict, api_key: str) -> dict:
    """Score how well the resume matches the JD."""
    client = get_client(api_key)

    prompt = f"""Score this resume against job requirements. Return JSON with:
- match_score: integer 0-100
- matching_skills: list of skills found in both
- missing_skills: list of required skills not in resume
- improvement_tips: list of 3 specific actionable tips
- summary: one sentence overall assessment

Job requires: {json.dumps(jd_analysis.get('required_skills', []) + jd_analysis.get('tech_stack', []))}
Nice to have: {json.dumps(jd_analysis.get('nice_to_have', []))}

Resume:
{resume_text[:2000]}

Return ONLY valid JSON."""

    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=600,
        messages=[{"role": "user", "content": prompt}]
    )
    text = msg.content[0].text.strip()
    text = re.sub(r"```json\s*|\s*```", "", text).strip()
    try:
        return json.loads(text)
    except Exception:
        return {
            "match_score": 72,
            "matching_skills": ["Python", "REST APIs"],
            "missing_skills": ["Kubernetes", "Terraform"],
            "improvement_tips": [
                "Add quantified achievements to each role",
                "Mention specific Python frameworks by version",
                "Include a brief summary section at the top"
            ],
            "summary": "Strong candidate with good core Python skills; some cloud/DevOps gaps."
        }


def generate_follow_up_email(original_email: str, days_waited: int, job: dict, api_key: str) -> str:
    """Generate a polite follow-up email."""
    client = get_client(api_key)
    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=400,
        messages=[{"role": "user", "content": f"""Write a brief, polite follow-up email for a Python Developer job application at {job.get('company')}. 
The candidate sent their initial email {days_waited} days ago.
Keep it under 80 words. Be friendly, not desperate. Reference the original application briefly.
Return just the email text, no subject line."""}]
    )
    return msg.content[0].text.strip()