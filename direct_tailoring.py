#!/usr/bin/env python3
"""
Direct Resume Tailoring System
Uses OpenAI API directly to aggressively tailor resumes to job postings
"""

import os
import re
from openai import OpenAI
import streamlit as st
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def extract_job_keywords(job_description: str) -> dict:
    """Extract keywords from job description using direct processing"""
    
    # Common technical skills patterns
    tech_patterns = [
        r'\b(?:python|java|javascript|typescript|go|rust|c\+\+|c#)\b',
        r'\b(?:kubernetes|k8s|docker|containerization|containers)\b',
        r'\b(?:aws|azure|gcp|cloud|lambda|s3|ec2)\b',
        r'\b(?:terraform|ansible|helm|jenkins|ci/cd)\b',
        r'\b(?:prometheus|grafana|monitoring|observability)\b',
        r'\b(?:microservices|api|rest|graphql)\b',
        r'\b(?:devops|sre|site reliability)\b',
        r'\b(?:linux|unix|windows|bash)\b'
    ]
    
    # Extract technical keywords
    tech_keywords = set()
    for pattern in tech_patterns:
        matches = re.findall(pattern, job_description.lower())
        tech_keywords.update(matches)
    
    # Extract action verbs
    action_verbs = re.findall(r'\b(?:develop|design|implement|manage|lead|create|build|deploy|monitor|optimize|architect|collaborate|maintain)\b', job_description.lower())
    
    # Extract company and role info
    company_match = re.search(r'company[:\s]+([^\n,\.]+)', job_description.lower())
    company = company_match.group(1).strip() if company_match else ""
    
    role_match = re.search(r'(?:position|role|title)[:\s]+([^\n,\.]+)', job_description.lower())
    role = role_match.group(1).strip() if role_match else ""
    
    return {
        'tech_keywords': list(tech_keywords),
        'action_verbs': list(set(action_verbs)),
        'company': company,
        'role': role,
        'full_text': job_description
    }

def create_aggressive_tailoring_prompt(original_resume: str, job_analysis: dict, aggressiveness_level: int = 8, include_keywords: bool = True, optimize_ats: bool = True) -> str:
    """Create a very specific prompt for aggressive resume tailoring"""
    
    # Adjust aggressiveness based on level (1-10 scale)
    if aggressiveness_level <= 3:
        intensity = "subtle"
        keyword_requirement = "some relevant"
        rewrite_instruction = "lightly modify"
    elif aggressiveness_level <= 6:
        intensity = "moderate"
        keyword_requirement = "most important"
        rewrite_instruction = "significantly adjust"
    else:  # 7-10
        intensity = "aggressive"
        keyword_requirement = "ALL"
        rewrite_instruction = "completely rewrite"
    
    # Build keyword instruction based on settings
    keyword_instruction = ""
    if include_keywords:
        keyword_instruction = f"- Use {keyword_requirement} technical keywords from the job posting"
    
    # Build ATS instruction based on settings
    ats_instruction = ""
    if optimize_ats:
        ats_instruction = "- Format for ATS systems: use standard headings, bullet points, and clear sections"
    
    prompt = f"""
You are an expert resume writer. Your job is to transform the following resume to match a specific job posting with {intensity} tailoring.

ORIGINAL RESUME:
{original_resume}

JOB ANALYSIS:
- Technical Keywords to Include: {', '.join(job_analysis['tech_keywords'])}
- Action Verbs to Use: {', '.join(job_analysis['action_verbs'])}
- Company: {job_analysis['company']}
- Role: {job_analysis['role']}

TRANSFORMATION REQUIREMENTS (Aggressiveness Level: {aggressiveness_level}/10):

1. PROFESSIONAL SUMMARY: {rewrite_instruction.title()} to include relevant keywords from the job posting. Make it align with this specific role.

2. TECHNICAL SKILLS: {"Add ALL technical keywords" if include_keywords else "Include relevant technical skills"} from the job posting. {"Reorganize skills to prioritize job requirements." if aggressiveness_level > 5 else "Adjust skills section as needed."}

3. WORK EXPERIENCE: {rewrite_instruction.title()} bullet points using:
   - Action verbs from the job posting
   {"- Technical keywords from the job requirements" if include_keywords else "- Relevant technical terms"}
   - Similar project types and responsibilities
   - Quantified results where possible

4. STRUCTURE: {"Optimize section order and add new sections if helpful for this role." if aggressiveness_level > 6 else "Keep existing structure but enhance content."}

CRITICAL RULES:
{keyword_instruction}
- Keep all information truthful but reframe it for this role
{"- Make the resume feel like it was written specifically for this job" if aggressiveness_level > 6 else "- Enhance the resume to better match this job"}
{ats_instruction}

OUTPUT FORMAT: Return ONLY the complete tailored resume in markdown format, nothing else.
"""
    
    return prompt

def tailor_resume_with_openai(original_resume: str, job_description: str, aggressiveness_level: int = 8, include_keywords: bool = True, optimize_ats: bool = True) -> str:
    """Use OpenAI API directly to tailor the resume"""
    
    try:
        # Initialize OpenAI client
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        # Analyze job posting
        job_analysis = extract_job_keywords(job_description)
        
        # Create tailoring prompt with aggressiveness level
        prompt = create_aggressive_tailoring_prompt(original_resume, job_analysis, aggressiveness_level, include_keywords, optimize_ats)
        
        # Adjust system message and temperature based on aggressiveness
        if aggressiveness_level <= 3:
            system_message = "You are an expert resume writer who makes subtle, professional adjustments to match job requirements while maintaining the original style."
            temperature = 0.3
        elif aggressiveness_level <= 6:
            system_message = "You are an expert resume writer who strategically tailors resumes to job postings, making significant improvements while keeping core content."
            temperature = 0.5
        else:  # 7-10
            system_message = "You are an expert resume writer who specializes in aggressively tailoring resumes to specific job postings. You completely rewrite content to match job requirements."
            temperature = 0.7
        
        # Call OpenAI API
        response = client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=[
                {
                    "role": "system", 
                    "content": system_message
                },
                {
                    "role": "user", 
                    "content": prompt
                }
            ],
            temperature=temperature,
            max_tokens=3000
        )
        
        tailored_resume = response.choices[0].message.content.strip()
        return tailored_resume
        
    except Exception as e:
        return f"Error tailoring resume: {str(e)}"

def main():
    """Test the direct tailoring system"""
    
    # Sample job description for testing
    job_description = """
    Senior DevOps Engineer - TechCorp Inc.
    
    We are seeking a Senior DevOps Engineer with expertise in:
    - Kubernetes orchestration and container management
    - AWS cloud services including EKS, Lambda, and CloudFormation
    - Infrastructure as Code using Terraform and Ansible
    - CI/CD pipeline development with Jenkins and GitLab
    - Monitoring solutions with Prometheus, Grafana, and ELK stack
    - Python scripting and automation
    - Docker containerization
    - Microservices architecture
    
    Responsibilities:
    - Architect and deploy scalable Kubernetes clusters
    - Implement automated deployment pipelines
    - Optimize cloud infrastructure costs
    - Monitor application performance and reliability
    """
    
    # Sample original resume
    original_resume = """
    # John Doe
    **Software Engineer**
    
    ## Experience
    ### Software Developer, ABC Corp
    - Worked on web applications
    - Used cloud technologies
    - Participated in team projects
    """
    
    print("🔧 Testing Direct Resume Tailoring...")
    print("=" * 60)
    
    # Test the tailoring
    result = tailor_resume_with_openai(original_resume, job_description)
    
    print("📋 ORIGINAL RESUME:")
    print("-" * 30)
    print(original_resume)
    
    print("\n🎯 TAILORED RESUME:")
    print("-" * 30)
    print(result)

if __name__ == "__main__":
    main()