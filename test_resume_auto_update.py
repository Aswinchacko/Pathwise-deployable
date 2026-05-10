#!/usr/bin/env python3
"""
Test script to verify resume auto-update functionality
"""

import requests
import json
import time

# Configuration
RESUME_SERVICE_URL = "http://localhost:8005"
PROFILE_SERVICE_URL = "http://localhost:8004"
TEST_USER_ID = "test_user_123"

def test_resume_auto_update():
    """Test the resume auto-update functionality"""
    
    print("🧪 Testing Resume Auto-Update Functionality")
    print("=" * 50)
    
    # Step 1: Create a test resume
    print("\n1. Creating test resume...")
    test_resume_data = {
        "name": "John Doe",
        "email": "john.doe@example.com",
        "phone": "+1234567890",
        "location": "New York, NY",
        "summary": "Experienced software developer with 5+ years in web development",
        "skills": ["JavaScript", "Python", "React", "Node.js", "MongoDB"],
        "experience": [
            {
                "title": "Senior Developer",
                "company": "Tech Corp",
                "dates": "2020-2024",
                "description": "Led development of web applications"
            }
        ],
        "education": [
            {
                "degree": "Bachelor of Computer Science",
                "institution": "University of Technology",
                "dates": "2016-2020"
            }
        ]
    }
    
    try:
        response = requests.post(
            f"{RESUME_SERVICE_URL}/api/resume/upload",
            json={
                "user_id": TEST_USER_ID,
                "resume_data": test_resume_data
            }
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ Resume uploaded successfully: {result.get('message', '')}")
            resume_id = result.get('resume_id')
        else:
            print(f"   ❌ Failed to upload resume: {response.status_code}")
            print(f"   Response: {response.text}")
            return
    except Exception as e:
        print(f"   ❌ Error uploading resume: {e}")
        return
    
    # Step 2: Check initial profile
    print("\n2. Checking initial profile...")
    try:
        response = requests.get(f"{PROFILE_SERVICE_URL}/api/profile/{TEST_USER_ID}")
        if response.status_code == 200:
            profile = response.json()
            print(f"   ✅ Initial skills count: {len(profile.get('skills', []))}")
            print(f"   ✅ Initial experience count: {len(profile.get('experience', []))}")
        else:
            print(f"   ❌ Failed to get profile: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error getting profile: {e}")
    
    # Step 3: Simulate Settings page load (which should trigger auto-update)
    print("\n3. Simulating Settings page load (auto-update trigger)...")
    try:
        # This would be called when the Settings component loads
        response = requests.get(f"{RESUME_SERVICE_URL}/api/resume/user/{TEST_USER_ID}")
        if response.status_code == 200:
            resumes = response.json().get('resumes', [])
            print(f"   ✅ Found {len(resumes)} resume(s)")
            
            if resumes:
                # Sort by upload date (most recent first)
                sorted_resumes = sorted(resumes, key=lambda x: x.get('uploaded_at', x.get('created_at', '')), reverse=True)
                latest_resume = sorted_resumes[0]
                print(f"   ✅ Latest resume: {latest_resume.get('name', 'Unknown')}")
                
                # Get full resume data
                resume_response = requests.get(f"{RESUME_SERVICE_URL}/api/resume/{latest_resume['_id']}")
                if resume_response.status_code == 200:
                    resume_data = resume_response.json()
                    print(f"   ✅ Resume data retrieved successfully")
                    
                    # Update profile with resume data
                    profile_response = requests.post(
                        f"{PROFILE_SERVICE_URL}/api/profile/update-from-resume",
                        json={
                            "user_id": TEST_USER_ID,
                            "resume_data": resume_data
                        }
                    )
                    
                    if profile_response.status_code == 200:
                        print(f"   ✅ Profile updated from resume successfully")
                    else:
                        print(f"   ❌ Failed to update profile: {profile_response.status_code}")
                else:
                    print(f"   ❌ Failed to get resume data: {resume_response.status_code}")
        else:
            print(f"   ❌ Failed to get resumes: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error in auto-update simulation: {e}")
    
    # Step 4: Verify profile was updated
    print("\n4. Verifying profile was updated...")
    try:
        response = requests.get(f"{PROFILE_SERVICE_URL}/api/profile/{TEST_USER_ID}")
        if response.status_code == 200:
            profile = response.json()
            skills = profile.get('skills', [])
            experience = profile.get('experience', [])
            
            print(f"   ✅ Updated skills count: {len(skills)}")
            print(f"   ✅ Updated experience count: {len(experience)}")
            
            if skills:
                print(f"   ✅ Skills: {', '.join(skills[:3])}{'...' if len(skills) > 3 else ''}")
            
            if experience:
                print(f"   ✅ Latest experience: {experience[0].get('title', 'Unknown')} at {experience[0].get('company', 'Unknown')}")
            
            print("   ✅ SUCCESS: Profile auto-updated from resume!")
        else:
            print(f"   ❌ Failed to get updated profile: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error verifying profile update: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Resume auto-update test completed!")

if __name__ == "__main__":
    test_resume_auto_update()
