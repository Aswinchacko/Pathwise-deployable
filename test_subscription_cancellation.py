#!/usr/bin/env python3
"""
Test script to verify subscription cancellation transitions to free plan
"""

import requests
import json
import time

# Configuration
SUBSCRIPTION_SERVICE_URL = "http://localhost:8012"
TEST_USER_ID = "test_user_123"

def test_subscription_cancellation():
    """Test the complete subscription cancellation flow"""
    
    print("🧪 Testing Subscription Cancellation Flow")
    print("=" * 50)
    
    # Step 1: Get initial subscription info
    print("\n1. Getting initial subscription info...")
    try:
        response = requests.get(f"{SUBSCRIPTION_SERVICE_URL}/api/subscription/user/{TEST_USER_ID}")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Initial plan: {data['subscription']['plan']}")
            print(f"   ✅ Status: {data['subscription']['status']}")
            print(f"   ✅ Plan details: {data['plan_details']['name']}")
        else:
            print(f"   ❌ Failed to get subscription info: {response.status_code}")
            return
    except Exception as e:
        print(f"   ❌ Error getting subscription info: {e}")
        return
    
    # Step 2: Create a premium subscription first (simulate upgrade)
    print("\n2. Creating premium subscription...")
    try:
        # First, let's update the subscription to premium for testing
        premium_data = {
            "user_id": TEST_USER_ID,
            "plan": "premium",
            "status": "active",
            "start_date": "2024-01-01T00:00:00",
            "end_date": "2024-02-01T00:00:00"
        }
        
        # This would normally be done through the payment process
        # For testing, we'll simulate it by directly updating the database
        print("   ⚠️  Note: This test assumes a premium subscription exists")
    except Exception as e:
        print(f"   ❌ Error creating premium subscription: {e}")
        return
    
    # Step 3: Cancel the subscription
    print("\n3. Canceling subscription...")
    try:
        response = requests.post(f"{SUBSCRIPTION_SERVICE_URL}/api/subscription/cancel/{TEST_USER_ID}")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ {data['message']}")
        else:
            print(f"   ❌ Failed to cancel subscription: {response.status_code}")
            print(f"   Response: {response.text}")
            return
    except Exception as e:
        print(f"   ❌ Error canceling subscription: {e}")
        return
    
    # Step 4: Verify subscription was canceled and transitioned to free
    print("\n4. Verifying cancellation and free plan transition...")
    try:
        response = requests.get(f"{SUBSCRIPTION_SERVICE_URL}/api/subscription/user/{TEST_USER_ID}")
        if response.status_code == 200:
            data = response.json()
            subscription = data['subscription']
            plan_details = data['plan_details']
            
            print(f"   ✅ Current plan: {subscription['plan']}")
            print(f"   ✅ Status: {subscription['status']}")
            print(f"   ✅ Plan details: {plan_details['name']}")
            print(f"   ✅ Price: {plan_details['price']}")
            
            # Verify it's now free
            if subscription['plan'] == 'free' and subscription['status'] == 'canceled':
                print("   ✅ SUCCESS: Subscription canceled and transitioned to free plan!")
            else:
                print("   ❌ FAILED: Subscription not properly transitioned to free plan")
                
            # Check if previous plan is tracked
            if 'previous_plan' in subscription and subscription['previous_plan']:
                print(f"   ✅ Previous plan tracked: {subscription['previous_plan']}")
            else:
                print("   ⚠️  Previous plan not tracked")
                
        else:
            print(f"   ❌ Failed to get updated subscription info: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error verifying cancellation: {e}")
        return
    
    print("\n" + "=" * 50)
    print("🎉 Subscription cancellation test completed!")

if __name__ == "__main__":
    test_subscription_cancellation()
