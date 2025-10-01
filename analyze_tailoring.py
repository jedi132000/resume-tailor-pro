#!/usr/bin/env python3
"""
Resume Tailoring Analysis Tool
Compares original and tailored resumes to measure customization effectiveness.
"""

import re
import os
from typing import Dict, List, Set, Tuple
from collections import Counter

def read_file_content(filepath: str) -> str:
    """Read and return file content."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"❌ File not found: {filepath}")
        return ""
    except Exception as e:
        print(f"❌ Error reading {filepath}: {e}")
        return ""

def extract_keywords(text: str) -> Set[str]:
    """Extract meaningful keywords from text."""
    # Convert to lowercase and remove special characters
    cleaned_text = re.sub(r'[^\w\s]', ' ', text.lower())
    
    # Split into words
    words = cleaned_text.split()
    
    # Filter out common words and short words
    stop_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'must', 'shall', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them', 'my', 'your', 'his', 'her', 'its', 'our', 'their'}
    
    meaningful_words = set()
    for word in words:
        if len(word) > 2 and word not in stop_words:
            meaningful_words.add(word)
    
    return meaningful_words

def extract_tech_skills(text: str) -> Set[str]:
    """Extract technical skills and technologies."""
    tech_patterns = [
        r'\b(?:kubernetes|k8s|docker|containerization)\b',
        r'\b(?:aws|azure|gcp|cloud)\b',
        r'\b(?:python|java|javascript|go|rust)\b',
        r'\b(?:terraform|ansible|helm)\b',
        r'\b(?:prometheus|grafana|monitoring)\b',
        r'\b(?:jenkins|cicd|devops)\b',
        r'\b(?:linux|unix|windows)\b',
        r'\b(?:git|gitlab|github)\b',
        r'\b(?:api|rest|graphql|microservices)\b',
        r'\b(?:sql|mysql|postgresql|mongodb)\b',
        r'\b(?:nginx|apache|load.balancing)\b',
        r'\b(?:security|sast|dast|vault)\b',
        r'\b(?:istio|cilium|networking)\b',
        r'\b(?:cost.optimization|rightsizing)\b'
    ]
    
    skills = set()
    text_lower = text.lower()
    
    for pattern in tech_patterns:
        matches = re.findall(pattern, text_lower)
        skills.update(matches)
    
    return skills

def calculate_content_overlap(original: str, tailored: str) -> float:
    """Calculate percentage of content overlap."""
    original_words = set(original.lower().split())
    tailored_words = set(tailored.lower().split())
    
    if not original_words:
        return 0.0
    
    overlap = len(original_words.intersection(tailored_words))
    return (overlap / len(original_words)) * 100

def analyze_structure_changes(original: str, tailored: str) -> Dict[str, any]:
    """Analyze structural changes between resumes."""
    original_sections = re.findall(r'^#+\s*(.+)$', original, re.MULTILINE)
    tailored_sections = re.findall(r'^#+\s*(.+)$', tailored, re.MULTILINE)
    
    original_bullets = len(re.findall(r'^\s*[-*]\s', original, re.MULTILINE))
    tailored_bullets = len(re.findall(r'^\s*[-*]\s', tailored, re.MULTILINE))
    
    return {
        'sections_original': len(original_sections),
        'sections_tailored': len(tailored_sections),
        'sections_added': max(0, len(tailored_sections) - len(original_sections)),
        'bullets_original': original_bullets,
        'bullets_tailored': tailored_bullets,
        'bullets_changed': tailored_bullets - original_bullets
    }

def analyze_customization_level(original: str, tailored: str, job_description: str = "") -> Dict[str, any]:
    """Analyze how much customization was applied."""
    
    # Basic metrics
    original_length = len(original)
    tailored_length = len(tailored)
    length_change_percent = ((tailored_length - original_length) / original_length * 100) if original_length > 0 else 0
    
    # Content overlap
    content_overlap = calculate_content_overlap(original, tailored)
    
    # Keyword analysis
    original_keywords = extract_keywords(original)
    tailored_keywords = extract_keywords(tailored)
    new_keywords = tailored_keywords - original_keywords
    
    # Tech skills analysis
    original_skills = extract_tech_skills(original)
    tailored_skills = extract_tech_skills(tailored)
    new_skills = tailored_skills - original_skills
    
    # Structure analysis
    structure_changes = analyze_structure_changes(original, tailored)
    
    # Job description alignment (if provided)
    job_alignment = 0
    if job_description:
        job_keywords = extract_keywords(job_description)
        tailored_job_match = len(tailored_keywords.intersection(job_keywords))
        job_alignment = (tailored_job_match / len(job_keywords) * 100) if job_keywords else 0
    
    return {
        'length_change_percent': round(length_change_percent, 2),
        'content_overlap_percent': round(content_overlap, 2),
        'customization_score': round(100 - content_overlap, 2),
        'new_keywords_count': len(new_keywords),
        'new_keywords': list(new_keywords)[:10],  # Show first 10
        'new_skills_count': len(new_skills),
        'new_skills': list(new_skills),
        'structure_changes': structure_changes,
        'job_alignment_score': round(job_alignment, 2) if job_description else None
    }

def print_analysis_report(analysis: Dict[str, any], original_file: str, tailored_file: str):
    """Print a comprehensive analysis report."""
    
    print("\n" + "="*80)
    print("📊 RESUME TAILORING EFFECTIVENESS ANALYSIS")
    print("="*80)
    
    print(f"\n📂 Files Analyzed:")
    print(f"   Original: {original_file}")
    print(f"   Tailored: {tailored_file}")
    
    print(f"\n📏 Content Changes:")
    print(f"   Length Change: {analysis['length_change_percent']:+.1f}%")
    print(f"   Content Overlap: {analysis['content_overlap_percent']:.1f}%")
    print(f"   Customization Score: {analysis['customization_score']:.1f}%")
    
    # Customization level assessment
    score = analysis['customization_score']
    if score < 10:
        level = "🔴 MINIMAL"
        recommendation = "Resume needs significant job-specific customization"
    elif score < 25:
        level = "🟡 MODERATE"  
        recommendation = "Good start, but more targeted changes needed"
    elif score < 50:
        level = "🟢 GOOD"
        recommendation = "Well customized with meaningful changes"
    else:
        level = "🟢 EXCELLENT"
        recommendation = "Highly tailored with extensive job-specific content"
    
    print(f"\n🎯 Customization Level: {level}")
    print(f"   Assessment: {recommendation}")
    
    print(f"\n🔤 New Keywords Added: {analysis['new_keywords_count']}")
    if analysis['new_keywords']:
        print(f"   Examples: {', '.join(analysis['new_keywords'])}")
    
    print(f"\n⚙️ New Technical Skills: {analysis['new_skills_count']}")
    if analysis['new_skills']:
        print(f"   Added: {', '.join(analysis['new_skills'])}")
    
    print(f"\n📋 Structure Changes:")
    struct = analysis['structure_changes']
    print(f"   Sections: {struct['sections_original']} → {struct['sections_tailored']} ({struct['sections_added']:+d})")
    print(f"   Bullet Points: {struct['bullets_original']} → {struct['bullets_tailored']} ({struct['bullets_changed']:+d})")
    
    if analysis.get('job_alignment_score'):
        print(f"\n🎯 Job Description Alignment: {analysis['job_alignment_score']:.1f}%")
    
    print("\n" + "="*80)

def main():
    """Main analysis function."""
    
    # File paths
    original_file = "Oladimeji_Oladipo.Md"
    tailored_file = "tailored_resume.md"
    job_file = "interview_materials.md"  # Contains job description
    
    print("🔍 Resume Tailoring Analysis")
    print("-" * 40)
    
    # Check if files exist
    if not os.path.exists(original_file):
        print(f"❌ Original resume not found: {original_file}")
        print("Available files:")
        for f in os.listdir('.'):
            if f.endswith(('.md', '.txt')):
                print(f"  - {f}")
        return
    
    if not os.path.exists(tailored_file):
        print(f"❌ Tailored resume not found: {tailored_file}")
        return
    
    # Read files
    original_content = read_file_content(original_file)
    tailored_content = read_file_content(tailored_file)
    job_content = read_file_content(job_file) if os.path.exists(job_file) else ""
    
    if not original_content or not tailored_content:
        print("❌ Could not read resume files")
        return
    
    # Perform analysis
    analysis = analyze_customization_level(original_content, tailored_content, job_content)
    
    # Print results
    print_analysis_report(analysis, original_file, tailored_file)
    
    # Recommendations
    print("\n💡 RECOMMENDATIONS:")
    
    if analysis['customization_score'] < 25:
        print("   1. Add more job-specific keywords from the job description")
        print("   2. Restructure experience bullets to match job requirements")
        print("   3. Emphasize relevant technologies and skills")
        print("   4. Add quantifiable achievements related to the role")
    
    if analysis['new_skills_count'] < 3:
        print("   5. Highlight more technical skills that match the job posting")
    
    if analysis['structure_changes']['bullets_changed'] < 5:
        print("   6. Rewrite more experience points to be job-specific")
    
    print("   7. Use action verbs that align with job description language")
    print("   8. Quantify impact and results wherever possible")

if __name__ == "__main__":
    main()