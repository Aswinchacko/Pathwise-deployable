#!/usr/bin/env python3
"""
Test script for analytics endpoints
"""
import requests
import json
from datetime import datetime

def test_analytics_endpoints():
    base_url = "http://localhost:8000/api/roadmap"
    
    print("🧪 Testing Analytics Endpoints")
    print("=" * 50)
    
    # Test analytics overview
    try:
        print("\n📊 Testing Analytics Overview...")
        response = requests.get(f"{base_url}/analytics/overview")
        if response.status_code == 200:
            data = response.json()
            print("✅ Analytics Overview - SUCCESS")
            print(f"   Total Roadmaps: {data.get('total_roadmaps', 0)}")
            print(f"   User Generated: {data.get('user_generated', 0)}")
            print(f"   CSV Imported: {data.get('csv_imported', 0)}")
            print(f"   Unique Users: {data.get('unique_users', 0)}")
            print(f"   Recent (30d): {data.get('recent_roadmaps_30d', 0)}")
            print(f"   Top Domains: {len(data.get('top_domains', []))}")
        else:
            print(f"❌ Analytics Overview - FAILED ({response.status_code})")
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ Analytics Overview - ERROR: {e}")
    
    # Test trends endpoint
    try:
        print("\n📈 Testing Analytics Trends...")
        response = requests.get(f"{base_url}/analytics/trends?days=30")
        if response.status_code == 200:
            data = response.json()
            print("✅ Analytics Trends - SUCCESS")
            print(f"   Daily Roadmaps: {len(data.get('daily_roadmaps', []))} days")
            print(f"   Domain Trends: {len(data.get('domain_trends', []))} entries")
            print(f"   User Activity: {len(data.get('user_activity', []))} days")
        else:
            print(f"❌ Analytics Trends - FAILED ({response.status_code})")
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ Analytics Trends - ERROR: {e}")
    
    # Test domain analytics
    try:
        print("\n🏷️ Testing Domain Analytics...")
        response = requests.get(f"{base_url}/analytics/domains")
        if response.status_code == 200:
            data = response.json()
            print("✅ Domain Analytics - SUCCESS")
            print(f"   Total Domains: {data.get('total_domains', 0)}")
            domains = data.get('domains', [])
            if domains:
                print("   Top 3 Domains:")
                for i, domain in enumerate(domains[:3]):
                    print(f"     {i+1}. {domain.get('domain', 'Unknown')}: {domain.get('total_roadmaps', 0)} roadmaps")
        else:
            print(f"❌ Domain Analytics - FAILED ({response.status_code})")
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ Domain Analytics - ERROR: {e}")
    
    print("\n" + "=" * 50)
    print("🎯 Analytics Testing Complete!")

if __name__ == "__main__":
    test_analytics_endpoints()
