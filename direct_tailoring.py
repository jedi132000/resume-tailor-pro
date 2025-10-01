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

def create_aggressive_tailoring_prompt(original_resume: str, job_analysis: dict) -> str:
    """Create a very specific prompt for aggressive resume tailoring"""
    
    prompt = f"""
You are an expert resume writer. Your job is to completely transform the following resume to perfectly match a specific job posting.

ORIGINAL RESUME:
{original_resume}

JOB ANALYSIS:
- Technical Keywords to Include: {', '.join(job_analysis['tech_keywords'])}
- Action Verbs to Use: {', '.join(job_analysis['action_verbs'])}
- Company: {job_analysis['company']}
- Role: {job_analysis['role']}

TRANSFORMATION REQUIREMENTS:

1. PROFESSIONAL SUMMARY: Completely rewrite to include at least 8 keywords from the job posting. Make it sound like someone who already works in this exact role.

2. TECHNICAL SKILLS: Add ALL technical keywords from the job posting. Reorganize skills to prioritize job requirements.

3. WORK EXPERIENCE: Rewrite EVERY bullet point using:
   - Action verbs from the job posting
   - Technical keywords from the job requirements
   - Similar project types and responsibilities
   - Quantified results where possible

4. STRUCTURE: Optimize section order and add new sections if helpful for this role.

CRITICAL RULES:
- Use EVERY technical keyword from the job posting somewhere in the resume
- Make the resume feel like it was written specifically for this job
- Keep all information truthful but reframe it aggressively for this role
- The result should be dramatically different from the original

OUTPUT FORMAT: Return ONLY the complete tailored resume in markdown format, nothing else.
"""
    
    return prompt

def tailor_resume_with_openai(original_resume: str, job_description: str) -> str:
    """Use OpenAI API directly to tailor the resume"""
    
    try:
        # Initialize OpenAI client
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        # Analyze job posting
        job_analysis = extract_job_keywords(job_description)
        
        # Create tailoring prompt
        prompt = create_aggressive_tailoring_prompt(original_resume, job_analysis)
        
        # Call OpenAI API
        response = client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=[
                {
                    "role": "system", 
                    "content": "You are an expert resume writer who specializes in aggressively tailoring resumes to specific job postings. You always include job-specific keywords and completely rewrite content to match job requirements."
                },
                {
                    "role": "user", 
                    "content": prompt
                }
            ],
            temperature=0.7,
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