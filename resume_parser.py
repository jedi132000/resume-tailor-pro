"""
Resume Parser - Extract Profile Information from Uploaded Resumes
================================================================

This module extracts key information from uploaded resume files and converts
them into the format needed by the job application system.
"""

import re
import json
import streamlit as st
from typing import Dict, Any, List, Optional
import PyPDF2
import docx2txt
from io import BytesIO

class ResumeParser:
    """Extract information from uploaded resume files"""
    
    def __init__(self):
        self.email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        self.phone_pattern = r'(\+?1?[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})'
        self.github_pattern = r'github\.com/([a-zA-Z0-9_-]+)'
        self.linkedin_pattern = r'linkedin\.com/in/([a-zA-Z0-9_-]+)'
        self.url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
    
    def extract_text_from_file(self, uploaded_file) -> str:
        """Extract text content from uploaded file"""
        try:
            file_extension = uploaded_file.name.lower().split('.')[-1]
            
            if file_extension == 'pdf':
                return self._extract_from_pdf(uploaded_file)
            elif file_extension in ['docx', 'doc']:
                return self._extract_from_docx(uploaded_file)
            elif file_extension == 'txt':
                return self._extract_from_txt(uploaded_file)
            else:
                st.error(f"Unsupported file type: {file_extension}")
                return ""
        
        except Exception as e:
            st.error(f"Error extracting text from file: {str(e)}")
            return ""
    
    def _extract_from_pdf(self, uploaded_file) -> str:
        """Extract text from PDF file"""
        try:
            pdf_reader = PyPDF2.PdfReader(BytesIO(uploaded_file.read()))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            st.error(f"Error reading PDF: {str(e)}")
            return ""
    
    def _extract_from_docx(self, uploaded_file) -> str:
        """Extract text from DOCX file"""
        try:
            return docx2txt.process(BytesIO(uploaded_file.read()))
        except Exception as e:
            st.error(f"Error reading DOCX: {str(e)}")
            return ""
    
    def _extract_from_txt(self, uploaded_file) -> str:
        """Extract text from TXT file"""
        try:
            return str(uploaded_file.read(), "utf-8")
        except Exception as e:
            st.error(f"Error reading TXT: {str(e)}")
            return ""
    
    def extract_contact_info(self, text: str) -> Dict[str, str]:
        """Extract contact information from resume text"""
        contact_info = {
            'name': '',
            'email': '',
            'phone': '',
            'github_url': '',
            'linkedin_url': '',
            'location': ''
        }
        
        # Extract email
        email_match = re.search(self.email_pattern, text)
        if email_match:
            contact_info['email'] = email_match.group(0)
        
        # Extract phone
        phone_match = re.search(self.phone_pattern, text)
        if phone_match:
            contact_info['phone'] = phone_match.group(0)
        
        # Extract GitHub URL
        github_match = re.search(self.github_pattern, text, re.IGNORECASE)
        if github_match:
            contact_info['github_url'] = f"https://github.com/{github_match.group(1)}"
        
        # Extract LinkedIn URL
        linkedin_match = re.search(self.linkedin_pattern, text, re.IGNORECASE)
        if linkedin_match:
            contact_info['linkedin_url'] = f"https://linkedin.com/in/{linkedin_match.group(1)}"
        
        # Extract name (assume first line or after common headers)
        name = self._extract_name(text)
        if name:
            contact_info['name'] = name
        
        # Extract location (look for city, state patterns)
        location = self._extract_location(text)
        if location:
            contact_info['location'] = location
        
        return contact_info
    
    def _extract_name(self, text: str) -> str:
        """Extract name from resume text"""
        lines = text.strip().split('\n')
        
        # Look for name in first few lines
        for line in lines[:5]:
            line = line.strip()
            if line and len(line.split()) >= 2:
                # Skip lines that look like headers or contact info
                if not any(keyword in line.lower() for keyword in [
                    'resume', 'cv', 'curriculum', '@', 'phone', 'email', 'address',
                    'linkedin', 'github', 'portfolio', 'website'
                ]):
                    # Check if it looks like a name (2-4 words, mostly alphabetic)
                    words = line.split()
                    if 2 <= len(words) <= 4 and all(word.replace('-', '').replace("'", '').isalpha() for word in words):
                        return line
        
        return ""
    
    def _extract_location(self, text: str) -> str:
        """Extract location from resume text"""
        # Look for common location patterns
        location_patterns = [
            r'([A-Z][a-z]+,?\s+[A-Z]{2})',  # City, ST
            r'([A-Z][a-z]+,?\s+[A-Z][a-z]+)',  # City, State
            r'([A-Z][a-z]+,?\s+[A-Z][a-z]+,?\s+[A-Z]{2})',  # City, State, Country
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        
        return ""
    
    def extract_skills(self, text: str) -> Dict[str, List[str]]:
        """Extract skills from resume text"""
        skills = {
            'programming_languages': [],
            'frameworks': [],
            'cloud_platforms': [],
            'tools': [],
            'databases': [],
            'other': []
        }
        
        # Common skill keywords
        programming_languages = [
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'ruby', 'go',
            'rust', 'swift', 'kotlin', 'php', 'scala', 'r', 'matlab', 'perl'
        ]
        
        frameworks = [
            'react', 'angular', 'vue', 'django', 'flask', 'spring', 'express',
            'fastapi', 'rails', 'laravel', 'kubernetes', 'docker', 'tensorflow',
            'pytorch', 'pandas', 'numpy', 'scikit-learn'
        ]
        
        cloud_platforms = [
            'aws', 'azure', 'google cloud', 'gcp', 'heroku', 'digitalocean',
            'linode', 'cloudflare', 'firebase', 'vercel', 'netlify'
        ]
        
        tools = [
            'git', 'github', 'gitlab', 'bitbucket', 'jenkins', 'travis',
            'circleci', 'docker', 'vagrant', 'ansible', 'terraform', 'puppet',
            'chef', 'nginx', 'apache', 'linux', 'ubuntu', 'centos', 'redhat'
        ]
        
        databases = [
            'postgresql', 'mysql', 'mongodb', 'redis', 'elasticsearch',
            'cassandra', 'dynamodb', 'sqlite', 'oracle', 'sql server'
        ]
        
        text_lower = text.lower()
        
        # Extract skills by category
        for lang in programming_languages:
            if lang in text_lower:
                skills['programming_languages'].append(lang.title())
        
        for framework in frameworks:
            if framework in text_lower:
                skills['frameworks'].append(framework.title())
        
        for cloud in cloud_platforms:
            if cloud in text_lower:
                skills['cloud_platforms'].append(cloud.upper() if cloud in ['aws', 'gcp'] else cloud.title())
        
        for tool in tools:
            if tool in text_lower:
                skills['tools'].append(tool.title())
        
        for db in databases:
            if db in text_lower:
                skills['databases'].append(db.title())
        
        # Remove duplicates and empty lists
        for category in skills:
            skills[category] = list(set(skills[category]))
        
        return skills
    
    def extract_experience(self, text: str) -> List[Dict[str, str]]:
        """Extract work experience from resume text"""
        # This is a simplified extraction - in a real implementation,
        # you might use more sophisticated NLP techniques
        
        experience = []
        
        # Look for common experience section headers
        experience_section = self._find_section(text, [
            'experience', 'work experience', 'professional experience',
            'employment', 'career', 'work history'
        ])
        
        if experience_section:
            # Try to parse individual jobs
            # This is a basic implementation - could be improved with better parsing
            job_entries = self._parse_job_entries(experience_section)
            experience.extend(job_entries)
        
        return experience
    
    def _find_section(self, text: str, section_headers: List[str]) -> str:
        """Find a specific section in the resume text"""
        lines = text.split('\n')
        section_start = -1
        
        for i, line in enumerate(lines):
            line_lower = line.lower().strip()
            if any(header in line_lower for header in section_headers):
                section_start = i
                break
        
        if section_start >= 0:
            # Find where this section ends (next major section or end of document)
            section_end = len(lines)
            for i in range(section_start + 1, len(lines)):
                line = lines[i].strip().lower()
                if any(header in line for header in [
                    'education', 'skills', 'projects', 'certifications', 'awards'
                ]):
                    section_end = i
                    break
            
            return '\n'.join(lines[section_start:section_end])
        
        return ""
    
    def _parse_job_entries(self, experience_text: str) -> List[Dict[str, str]]:
        """Parse individual job entries from experience section"""
        # This is a simplified parser - could be much more sophisticated
        jobs = []
        
        # Split by potential job separators
        entries = re.split(r'\n\s*\n', experience_text)
        
        for entry in entries:
            if len(entry.strip()) > 50:  # Ignore very short entries
                job = self._parse_single_job(entry)
                if job:
                    jobs.append(job)
        
        return jobs
    
    def _parse_single_job(self, job_text: str) -> Optional[Dict[str, str]]:
        """Parse a single job entry"""
        lines = [line.strip() for line in job_text.split('\n') if line.strip()]
        
        if len(lines) < 2:
            return None
        
        # First line usually contains title and company
        first_line = lines[0]
        
        # Try to extract title and company
        title = ""
        company = ""
        
        # Look for common separators
        if ' at ' in first_line:
            parts = first_line.split(' at ', 1)
            title = parts[0].strip()
            company = parts[1].strip()
        elif ' - ' in first_line:
            parts = first_line.split(' - ', 1)
            title = parts[0].strip()
            company = parts[1].strip()
        elif ',' in first_line:
            parts = first_line.split(',', 1)
            title = parts[0].strip()
            company = parts[1].strip()
        else:
            title = first_line
        
        # Extract dates (simplified)
        dates = ""
        for line in lines[1:3]:  # Check first couple lines for dates
            date_match = re.search(r'(\d{4}.*?\d{4}|\d{4}.*?present)', line, re.IGNORECASE)
            if date_match:
                dates = date_match.group(1)
                break
        
        # Description is remaining text
        description = ' '.join(lines[1:])
        
        return {
            'title': title,
            'company': company,
            'dates': dates,
            'description': description[:200] + '...' if len(description) > 200 else description
        }
    
    def generate_professional_summary(self, text: str, contact_info: Dict[str, str], 
                                    skills: Dict[str, List[str]]) -> str:
        """Generate a professional summary from resume content"""
        
        # Extract key information
        name = contact_info.get('name', 'Professional')
        all_skills = []
        for skill_list in skills.values():
            all_skills.extend(skill_list)
        
        # Look for years of experience
        experience_match = re.search(r'(\d+)\+?\s*years?\s+(?:of\s+)?experience', text, re.IGNORECASE)
        years_exp = experience_match.group(1) if experience_match else "several"
        
        # Try to identify primary role/field
        common_roles = [
            'software engineer', 'developer', 'architect', 'manager', 'analyst',
            'consultant', 'specialist', 'lead', 'senior', 'principal', 'director'
        ]
        
        primary_role = ""
        text_lower = text.lower()
        for role in common_roles:
            if role in text_lower:
                primary_role = role.title()
                break
        
        if not primary_role:
            primary_role = "Professional"
        
        # Generate summary
        summary_parts = []
        
        if name and name != "Professional":
            summary_parts.append(f"{name} is a")
        else:
            summary_parts.append("A")
        
        summary_parts.append(f"seasoned {primary_role} with {years_exp} years of experience")
        
        if skills.get('cloud_platforms'):
            summary_parts.append(f"specializing in {', '.join(skills['cloud_platforms'][:3])} cloud platforms")
        
        if skills.get('programming_languages'):
            summary_parts.append(f"Expert in {', '.join(skills['programming_languages'][:3])}")
        
        if skills.get('frameworks') or skills.get('tools'):
            tech_skills = (skills.get('frameworks', []) + skills.get('tools', []))[:3]
            if tech_skills:
                summary_parts.append(f"and proficient with {', '.join(tech_skills)}")
        
        summary_parts.append("Proven track record of delivering high-quality solutions and driving innovation in technology-focused environments.")
        
        return " ".join(summary_parts)
    
    def parse_resume_to_profile(self, uploaded_file) -> Dict[str, Any]:
        """Main method to parse resume file into profile format"""
        
        # Extract text
        text = self.extract_text_from_file(uploaded_file)
        
        if not text:
            return {}
        
        # Extract information
        contact_info = self.extract_contact_info(text)
        skills = self.extract_skills(text)
        experience = self.extract_experience(text)
        
        # Generate professional summary
        professional_summary = self.generate_professional_summary(text, contact_info, skills)
        
        # Create profile structure
        profile = {
            'name': contact_info.get('name', ''),
            'email': contact_info.get('email', ''),
            'phone': contact_info.get('phone', ''),
            'location': contact_info.get('location', ''),
            'github_url': contact_info.get('github_url', ''),
            'linkedin_url': contact_info.get('linkedin_url', ''),
            'website': '',
            'personal_writeup': professional_summary,
            'skills': skills,
            'work_experience': experience,
            'education': [],  # Could be extracted similarly
            'certifications': [],  # Could be extracted similarly
            'projects': []  # Could be extracted similarly
        }
        
        return profile

def extract_profile_from_resume(uploaded_file) -> Dict[str, Any]:
    """Convenience function to extract profile from uploaded resume"""
    parser = ResumeParser()
    return parser.parse_resume_to_profile(uploaded_file)