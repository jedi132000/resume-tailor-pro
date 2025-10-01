"""
User Profile Management System for Job Application Assistant
Handles dynamic user profile creation, validation, and storage
"""

import json
import os
import streamlit as st
from typing import Dict, Any, List

class UserProfileManager:
    """Manages user profiles for the job application assistant"""
    
    def __init__(self, profile_file: str = "user_profiles.json"):
        self.profile_file = profile_file
        self.ensure_profile_file_exists()
    
    def ensure_profile_file_exists(self):
        """Ensure the profile file exists"""
        if not os.path.exists(self.profile_file):
            self.save_profiles({})
    
    def get_default_profile(self) -> Dict[str, Any]:
        """Get default empty profile structure"""
        return {
            'name': '',
            'email': '',
            'phone': '',
            'location': '',
            'github_url': '',
            'linkedin_url': '',
            'website': '',
            'personal_writeup': '',
            'education': [],
            'certifications': [],
            'work_experience': [],
            'skills': {
                'cloud_platforms': [],
                'programming_languages': [],
                'frameworks': [],
                'tools': [],
                'databases': [],
                'other': []
            },
            'projects': []
        }
    
    def load_profiles(self) -> Dict[str, Any]:
        """Load all user profiles from file"""
        try:
            with open(self.profile_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    def save_profiles(self, profiles: Dict[str, Any]) -> bool:
        """Save all profiles to file"""
        try:
            with open(self.profile_file, 'w', encoding='utf-8') as f:
                json.dump(profiles, f, indent=2)
            return True
        except (OSError, IOError) as e:
            st.error(f"Error saving profiles: {str(e)}")
            return False
    
    def get_profile(self, user_id: str) -> Dict[str, Any]:
        """Get specific user profile"""
        profiles = self.load_profiles()
        return profiles.get(user_id, self.get_default_profile())
    
    def save_profile(self, user_id: str, profile: Dict[str, Any]) -> bool:
        """Save specific user profile"""
        profiles = self.load_profiles()
        profiles[user_id] = profile
        return self.save_profiles(profiles)
    
    def delete_profile(self, user_id: str) -> bool:
        """Delete specific user profile"""
        profiles = self.load_profiles()
        if user_id in profiles:
            del profiles[user_id]
            return self.save_profiles(profiles)
        return True
    
    def list_profiles(self) -> List[str]:
        """List all available profile names"""
        profiles = self.load_profiles()
        return list(profiles.keys())
    
    def validate_profile(self, profile: Dict[str, Any]) -> tuple[bool, List[str]]:
        """Validate profile completeness"""
        required_fields = ['name', 'email', 'personal_writeup']
        missing_fields = []
        
        for field in required_fields:
            value = profile.get(field, '')
            if not value or not str(value).strip():
                missing_fields.append(field)
        
        return len(missing_fields) == 0, missing_fields
    
    def profile_to_crew_inputs(self, profile: Dict[str, Any], job_url: str = '') -> Dict[str, str]:
        """Convert profile to CrewAI input format"""
        return {
            'job_posting_url': job_url,
            'github_url': profile.get('github_url', ''),
            'personal_writeup': profile.get('personal_writeup', '')
        }

def render_profile_selector():
    """Render profile selection UI"""
    manager = UserProfileManager()
    
    st.subheader("👤 User Profile Selection")
    
    # Get available profiles
    profiles = manager.list_profiles()
    
    # Profile selection
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if profiles:
            selected_profile = st.selectbox(
                "Select Profile:",
                ["[Create New Profile]"] + profiles,
                key="profile_selector"
            )
        else:
            selected_profile = "[Create New Profile]"
            st.info("No profiles found. Create your first profile below.")
    
    with col2:
        if profiles and st.button("🗑️ Delete Selected", disabled=selected_profile == "[Create New Profile]"):
            if st.session_state.get('confirm_delete'):
                manager.delete_profile(selected_profile)
                st.success(f"Profile '{selected_profile}' deleted!")
                st.rerun()
            else:
                st.session_state.confirm_delete = True
                st.warning("Click again to confirm deletion")
    
    # Load selected profile
    if selected_profile != "[Create New Profile]":
        profile = manager.get_profile(selected_profile)
        st.session_state.current_profile_id = selected_profile
        st.session_state.user_profile = profile
        st.success(f"✅ Profile '{selected_profile}' loaded!")
        return True
    else:
        # Create new profile mode
        new_name = st.text_input("New Profile Name:", key="new_profile_name")
        if new_name and st.button("➕ Create Profile"):
            if new_name in profiles:
                st.error("Profile name already exists!")
            else:
                st.session_state.current_profile_id = new_name
                st.session_state.user_profile = manager.get_default_profile()
                st.success(f"✅ New profile '{new_name}' created!")
                return True
    
    return False

def render_profile_form():
    """Render the profile editing form"""
    if 'user_profile' not in st.session_state:
        st.session_state.user_profile = UserProfileManager().get_default_profile()
    
    profile = st.session_state.user_profile
    manager = UserProfileManager()
    
    st.subheader("📝 Profile Information")
    
    # Basic Information
    with st.expander("📋 Basic Information", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            profile['name'] = st.text_input("Full Name*", value=profile.get('name', ''))
            profile['email'] = st.text_input("Email Address*", value=profile.get('email', ''))
            profile['phone'] = st.text_input("Phone Number", value=profile.get('phone', ''))
        
        with col2:
            profile['location'] = st.text_input("Location", value=profile.get('location', ''))
            profile['github_url'] = st.text_input("GitHub URL", value=profile.get('github_url', ''))
            profile['linkedin_url'] = st.text_input("LinkedIn URL", value=profile.get('linkedin_url', ''))
        
        profile['website'] = st.text_input("Website/Portfolio", value=profile.get('website', ''))
    
    # Professional Summary
    with st.expander("📄 Professional Summary", expanded=True):
        profile['personal_writeup'] = st.text_area(
            "Professional Summary* (Describe your experience, skills, and career goals)",
            value=profile.get('personal_writeup', ''),
            height=120,
            help="This will be used to tailor your resume for specific jobs. Be detailed about your experience and skills."
        )
    
    # Technical Skills
    with st.expander("🛠️ Technical Skills", expanded=False):
        skills_col1, skills_col2 = st.columns(2)
        
        with skills_col1:
            cloud_text = st.text_area(
                "Cloud Platforms (one per line)",
                value='\n'.join(profile.get('skills', {}).get('cloud_platforms', [])),
                help="e.g., AWS, Azure, Google Cloud"
            )
            profile.setdefault('skills', {})['cloud_platforms'] = [s.strip() for s in cloud_text.split('\n') if s.strip()]
            
            programming_text = st.text_area(
                "Programming Languages (one per line)",
                value='\n'.join(profile.get('skills', {}).get('programming_languages', [])),
                help="e.g., Python, JavaScript, Java"
            )
            profile['skills']['programming_languages'] = [s.strip() for s in programming_text.split('\n') if s.strip()]
            
            frameworks_text = st.text_area(
                "Frameworks & Libraries (one per line)",
                value='\n'.join(profile.get('skills', {}).get('frameworks', [])),
                help="e.g., React, Django, Kubernetes"
            )
            profile['skills']['frameworks'] = [s.strip() for s in frameworks_text.split('\n') if s.strip()]
        
        with skills_col2:
            tools_text = st.text_area(
                "Tools & Technologies (one per line)",
                value='\n'.join(profile.get('skills', {}).get('tools', [])),
                help="e.g., Git, Docker, Terraform"
            )
            profile['skills']['tools'] = [s.strip() for s in tools_text.split('\n') if s.strip()]
            
            databases_text = st.text_area(
                "Databases (one per line)",
                value='\n'.join(profile.get('skills', {}).get('databases', [])),
                help="e.g., PostgreSQL, MongoDB, Redis"
            )
            profile['skills']['databases'] = [s.strip() for s in databases_text.split('\n') if s.strip()]
            
            other_text = st.text_area(
                "Other Skills (one per line)",
                value='\n'.join(profile.get('skills', {}).get('other', [])),
                help="Any other relevant skills"
            )
            profile['skills']['other'] = [s.strip() for s in other_text.split('\n') if s.strip()]
    
    # Certifications
    with st.expander("🏆 Certifications", expanded=False):
        cert_text = st.text_area(
            "Certifications (one per line)",
            value='\n'.join(profile.get('certifications', [])),
            help="e.g., AWS Solutions Architect, CKA, Google Cloud Professional"
        )
        profile['certifications'] = [s.strip() for s in cert_text.split('\n') if s.strip()]
    
    # Save/Validation Section
    st.subheader("💾 Save Profile")
    
    # Validation
    is_valid, missing_fields = manager.validate_profile(profile)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        if st.button("💾 Save Profile", type="primary"):
            if 'current_profile_id' not in st.session_state:
                st.error("No profile selected. Please select or create a profile first.")
            else:
                if manager.save_profile(st.session_state.current_profile_id, profile):
                    st.success("✅ Profile saved successfully!")
                else:
                    st.error("❌ Failed to save profile")
    
    with col2:
        if st.button("🔄 Reset Form"):
            st.session_state.user_profile = manager.get_default_profile()
            st.rerun()
    
    # Validation status
    if missing_fields:
        st.warning(f"⚠️ Missing required fields: {', '.join(missing_fields)}")
    else:
        st.success("✅ Profile is complete and ready to use!")
    
    return is_valid

def render_user_profile_page():
    """Main user profile management page"""
    st.header("👤 User Profile Management")
    st.markdown("Configure your personal information to generate accurate, personalized resumes and cover letters.")
    
    # Initialize session state
    if 'user_profile' not in st.session_state:
        st.session_state.user_profile = UserProfileManager().get_default_profile()
    
    # Profile selection section
    profile_selected = render_profile_selector()
    
    st.markdown("---")
    
    # Profile form section (only show if profile is selected)
    if profile_selected or st.session_state.get('current_profile_id'):
        render_profile_form()
    else:
        st.info("👆 Please select an existing profile or create a new one to continue.")

# Export functions for use in main app
__all__ = ['UserProfileManager', 'render_user_profile_page', 'render_profile_selector', 'render_profile_form']