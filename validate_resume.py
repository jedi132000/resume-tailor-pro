#!/usr/bin/env python3
"""
Resume Validation Script
Checks generated resumes for fictional content and provides warnings
"""

import re
from pathlib import Path

# Known fictional companies/content that should trigger warnings
FICTIONAL_CONTENT_PATTERNS = [
    # Fictional companies
    r"founder.*crewai",
    r"software engineer.*clearbit", 
    r"worked at.*clearbit",
    r"founded crewai",
    
    # Suspicious metrics (overly specific fake percentages)
    r"\d+% increase in.*productivity",
    r"\d+% improvement in.*efficiency", 
    r"resulting in.*\d+%.*increase",
    
    # Generic template language
    r"\[start date\]",
    r"\[end date\]", 
    r"\[university name\]",
    r"\[graduation year\]",
    r"\[company name\]",
    
    # Common fake achievements
    r"led.*team.*resulting in.*%",
    r"implemented.*framework.*enhancing",
    r"developed.*solutions.*leading to.*%",
    
    # Fictional projects (common template projects)
    r"activemodel serializers.*contributed",
    r"gamification gem.*created", 
    r"authentication solutions.*developed",
]

SUSPICIOUS_PHRASES = [
    "extensive experience",
    "proven track record", 
    "dynamic and results-driven",
    "innovative solutions",
    "collaborative intelligence",
    "orchestrating role-playing autonomous AI agents",
    "cross-functional teams in an agile environment",
    "data-driven decision-making processes",
]

def validate_resume(file_path):
    """Validate resume content for fictional elements"""
    print(f"🔍 Validating resume: {file_path}")
    
    try:
        with open(file_path, 'r') as f:
            content = f.read().lower()
    except FileNotFoundError:
        print(f"❌ File not found: {file_path}")
        return False
    
    issues_found = []
    
    # Check for fictional content patterns
    for pattern in FICTIONAL_CONTENT_PATTERNS:
        matches = re.findall(pattern, content, re.IGNORECASE)
        if matches:
            issues_found.append(f"🚨 FICTIONAL CONTENT: Found pattern '{pattern}' - {matches}")
    
    # Check for suspicious phrases
    for phrase in SUSPICIOUS_PHRASES:
        if phrase.lower() in content:
            issues_found.append(f"⚠️  SUSPICIOUS PHRASE: '{phrase}' (commonly used in templates)")
    
    # Check for placeholder content
    placeholder_patterns = [
        r"\[.*\]",  # Any bracketed placeholder
        r"todo:.*",
        r"tbd.*", 
        r"please provide.*",
    ]
    
    for pattern in placeholder_patterns:
        matches = re.findall(pattern, content, re.IGNORECASE)
        if matches:
            issues_found.append(f"📝 PLACEHOLDER FOUND: {matches}")
    
    # Report results
    if issues_found:
        print("❌ VALIDATION FAILED - Issues found:")
        for issue in issues_found:
            print(f"   {issue}")
        print(f"\n💡 RECOMMENDATION: This resume contains fictional or template content.")
        print("   Please update with actual information before using.")
        return False
    else:
        print("✅ VALIDATION PASSED - No fictional content detected")
        return True

def check_for_real_content(file_path):
    """Check if resume has real, personalized content"""
    print(f"\n📋 Checking for personalized content...")
    
    try:
        with open(file_path, 'r') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"❌ File not found: {file_path}")
        return False
    
    # Positive indicators of real content
    real_content_indicators = [
        r"github\.com/[a-zA-Z0-9_-]+",  # GitHub profile
        r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",  # Email address
        r"\(\d{4}\)",  # Year in parentheses (graduation, etc.)
        r"university of.*|.*college|.*institute",  # Real educational institutions
    ]
    
    real_indicators_found = 0
    for pattern in real_content_indicators:
        if re.search(pattern, content, re.IGNORECASE):
            real_indicators_found += 1
    
    if real_indicators_found >= 2:
        print("✅ Resume appears to have personalized content")
        return True
    else:
        print("⚠️  Resume may be mostly template content")
        print("   Consider adding more personal information")
        return False

def main():
    """Main validation function"""
    print("🚀 Resume Content Validation Tool")
    print("=" * 50)
    
    resume_file = Path("tailored_resume.md")
    
    if not resume_file.exists():
        print(f"❌ Resume file not found: {resume_file}")
        print("💡 Run the job application tailor first to generate a resume.")
        return
    
    # Run validation checks
    is_fictional_free = validate_resume(resume_file)
    has_real_content = check_for_real_content(resume_file)
    
    print(f"\n" + "=" * 50)
    if is_fictional_free and has_real_content:
        print("🎉 RESUME VALIDATION: PASSED")
        print("✅ Your resume appears to be ready for use!")
    else:
        print("❌ RESUME VALIDATION: NEEDS ATTENTION")
        print("📝 Please review and update your resume with actual information.")
        print(f"💡 Use the USER_PROFILE_FORM.md to provide your real information.")

if __name__ == "__main__":
    main()