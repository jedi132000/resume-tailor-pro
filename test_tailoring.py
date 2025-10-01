#!/usr/bin/env python3
"""
Test Resume Tailoring Effectiveness
===================================

This script tests whether the resume tailoring is working effectively
by comparing the original resume with the tailored output.
"""

import os
import re
from typing import Dict, List

def read_file_if_exists(filename: str) -> str:
    """Read file content if it exists"""
    if os.path.exists(filename):
        with open(filename, 'r', encoding='utf-8') as f:
            return f.read()
    return ""

def extract_keywords(text: str) -> List[str]:
    """Extract potential keywords from text"""
    # Simple keyword extraction - could be more sophisticated
    words = re.findall(r'\b[A-Za-z]+\b', text.lower())
    # Filter out common words
    common_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'been', 'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'must'}
    keywords = [word for word in words if len(word) > 3 and word not in common_words]
    return list(set(keywords))

def analyze_tailoring_effectiveness():
    """Analyze how well the resume was tailored"""
    print("🔍 Resume Tailoring Analysis")
    print("=" * 50)
    
    # Read original resume (from your Oladimeji_Oladipo.md)
    original_resume = read_file_if_exists("Oladimeji_Oladipo.Md")
    
    # Read tailored resume
    tailored_resume = read_file_if_exists("tailored_resume.md")
    
    if not original_resume:
        print("❌ Original resume (Oladimeji_Oladipo.Md) not found")
        return
    
    if not tailored_resume:
        print("❌ Tailored resume (tailored_resume.md) not found")
        print("💡 Please run the job application tailor first")
        return
    
    print(f"📄 Original resume length: {len(original_resume)} characters")
    print(f"📄 Tailored resume length: {len(tailored_resume)} characters")
    print()
    
    # Check for structural differences
    print("🔍 Structural Analysis:")
    
    # Check if section order changed
    original_sections = re.findall(r'^##?\s+(.+)$', original_resume, re.MULTILINE)
    tailored_sections = re.findall(r'^##?\s+(.+)$', tailored_resume, re.MULTILINE)
    
    print(f"📋 Original sections: {len(original_sections)}")
    print(f"📋 Tailored sections: {len(tailored_sections)}")
    
    if original_sections != tailored_sections:
        print("✅ Section structure was modified")
        print(f"   Original: {original_sections[:3]}...")
        print(f"   Tailored: {tailored_sections[:3]}...")
    else:
        print("⚠️ Section structure appears unchanged")
    
    print()
    
    # Check for keyword changes
    print("🔍 Keyword Analysis:")
    original_keywords = set(extract_keywords(original_resume))
    tailored_keywords = set(extract_keywords(tailored_resume))
    
    new_keywords = tailored_keywords - original_keywords
    removed_keywords = original_keywords - tailored_keywords
    
    print(f"📊 Original unique keywords: {len(original_keywords)}")
    print(f"📊 Tailored unique keywords: {len(tailored_keywords)}")
    
    if new_keywords:
        print(f"✅ New keywords added: {len(new_keywords)}")
        print(f"   Examples: {list(new_keywords)[:5]}")
    else:
        print("⚠️ No new keywords detected")
    
    if removed_keywords:
        print(f"📝 Keywords removed: {len(removed_keywords)}")
    
    print()
    
    # Check for job-specific customization
    print("🎯 Job-Specific Customization Check:")
    
    # Look for common job-tailoring indicators
    tailoring_indicators = [
        'requirements', 'qualifications', 'experience', 'skills',
        'technologies', 'frameworks', 'tools', 'platforms'
    ]
    
    customization_score = 0
    for indicator in tailoring_indicators:
        if indicator in tailored_resume.lower():
            customization_score += 1
    
    print(f"📈 Customization score: {customization_score}/{len(tailoring_indicators)}")
    
    # Check if professional summary was rewritten
    original_summary = ""
    tailored_summary = ""
    
    # Extract summary sections
    original_match = re.search(r'## Summary(.*?)(?=##|\Z)', original_resume, re.DOTALL | re.IGNORECASE)
    if original_match:
        original_summary = original_match.group(1).strip()
    
    tailored_match = re.search(r'## (?:Professional )?Summary(.*?)(?=##|\Z)', tailored_resume, re.DOTALL | re.IGNORECASE)
    if tailored_match:
        tailored_summary = tailored_match.group(1).strip()
    
    if original_summary and tailored_summary:
        if original_summary != tailored_summary:
            print("✅ Professional summary was customized")
            print(f"   Length change: {len(original_summary)} → {len(tailored_summary)} chars")
        else:
            print("⚠️ Professional summary appears unchanged")
    
    print()
    
    # Overall assessment
    print("📋 Overall Assessment:")
    
    issues = []
    improvements = []
    
    if len(tailored_resume) < len(original_resume) * 0.8:
        issues.append("Tailored resume is significantly shorter")
    elif len(tailored_resume) > len(original_resume) * 1.5:
        improvements.append("Resume was expanded with relevant content")
    
    if not new_keywords:
        issues.append("No job-specific keywords were added")
    else:
        improvements.append(f"{len(new_keywords)} job-relevant keywords added")
    
    if customization_score < 3:
        issues.append("Low job-specific customization detected")
    else:
        improvements.append("Good job-specific customization level")
    
    if issues:
        print("⚠️ Potential Issues:")
        for issue in issues:
            print(f"   • {issue}")
    
    if improvements:
        print("✅ Improvements Detected:")
        for improvement in improvements:
            print(f"   • {improvement}")
    
    if not issues and improvements:
        print("🎉 Resume tailoring appears to be working effectively!")
    elif issues and not improvements:
        print("❌ Resume tailoring needs improvement")
    else:
        print("📝 Mixed results - some tailoring detected but could be enhanced")
    
    print("\n💡 Recommendations:")
    if not new_keywords:
        print("   • Check if job posting URL is accessible")
        print("   • Verify that job requirements are being extracted properly")
    if customization_score < 3:
        print("   • Review the resume_strategy_task configuration")
        print("   • Ensure agents have access to job requirements")
    
    print("\n📁 Files analyzed:")
    print(f"   • Original: Oladimeji_Oladipo.Md ({len(original_resume)} chars)")
    print(f"   • Tailored: tailored_resume.md ({len(tailored_resume)} chars)")

if __name__ == "__main__":
    analyze_tailoring_effectiveness()