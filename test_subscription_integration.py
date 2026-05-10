#!/usr/bin/env python3
"""
Test script for PathWise Subscription Service Integration
Tests the complete payment flow from API to MongoDB
"""

import requests
import json
import time
from datetime import datetime

# Configuration
API_BASE = "http://localhost:8006/api/subscription"
TEST_USER_ID = "test_user_integration_123"

def test_api_connection():
    """Test if the subscription service is running"""
    try:
        response = requests.get(f"{API_BASE.replace('/api/subscription', '')}/health")
        if response.status_code == 200:
            print("✅ Subscription service is running")
            return True
        else:
            print("❌ Subscription service health check failed")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to subscription service: {e}")
        return False

def test_get_plans():
    """Test getting subscription plans"""
    try:
        response = requests.get(f"{API_BASE}/plans")
        if response.status_code == 200:
            plans = response.json()
            print(f"✅ Retrieved {len(plans)} subscription plans")
            for plan in plans:
                print(f"   - {plan['name']}: ₹{plan['price']}")
            return True
        else:
            print(f"❌ Failed to get plans: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error getting plans: {e}")
        return False

def test_get_user_subscription():
    """Test getting user subscription (should create free plan if not exists)"""
    try:
        response = requests.get(f"{API_BASE}/user/{TEST_USER_ID}")
        if response.status_code == 200:
            data = response.json()
            subscription = data.get('subscription', {})
            print(f"✅ User subscription: {subscription.get('plan', 'unknown')} - {subscription.get('status', 'unknown')}")
            return True
        else:
            print(f"❌ Failed to get user subscription: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error getting user subscription: {e}")
        return False

def test_create_order():
    """Test creating a payment order"""
    try:
        order_data = {
            "user_id": TEST_USER_ID,
            "plan": "premium"
        }
        response = requests.post(f"{API_BASE}/create-order", json=order_data)
        if response.status_code == 200:
            order = response.json()
            print(f"✅ Created order: {order.get('order_id')}")
            print(f"   Amount: ₹{order.get('amount')}")
            return order
        else:
            print(f"❌ Failed to create order: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Error creating order: {e}")
        return None

def test_process_payment():
    """Test processing a payment"""
    try:
        payment_data = {
            "user_id": TEST_USER_ID,
            "plan": "premium",
            "payment_method": "card",
            "card_number": "4242424242424242",
            "expiry_month": "12",
            "expiry_year": "25",
            "cvv": "123",
            "cardholder_name": "Test User",
            "email": "test@example.com",
            "phone": "+919876543210"
        }
        
        print("🔄 Processing payment...")
        response = requests.post(f"{API_BASE}/process-payment", json=payment_data)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Payment successful!")
            print(f"   Plan: {result.get('plan')}")
            print(f"   Payment ID: {result.get('payment_id')}")
            print(f"   Order ID: {result.get('order_id')}")
            return True
        else:
            print(f"❌ Payment failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error processing payment: {e}")
        return False

def test_feature_access():
    """Test checking feature access after payment"""
    try:
        features = ["roadmaps", "projects", "resources", "opportunities", "mentorship"]
        
        for feature in features:
            response = requests.get(f"{API_BASE}/feature-access/{TEST_USER_ID}/{feature}")
            if response.status_code == 200:
                access = response.json()
                status = "✅" if access.get('allowed') else "❌"
                print(f"{status} {feature}: {access.get('current_usage', 0)}/{access.get('limit', 0)} (Plan: {access.get('plan')})")
            else:
                print(f"❌ Failed to check {feature} access: {response.status_code}")
    except Exception as e:
        print(f"❌ Error checking feature access: {e}")

def test_verify_subscription_update():
    """Verify that subscription was updated in the system"""
    try:
        response = requests.get(f"{API_BASE}/user/{TEST_USER_ID}")
        if response.status_code == 200:
            data = response.json()
            subscription = data.get('subscription', {})
            plan_details = data.get('plan_details', {})
            
            print(f"\n📊 Final Subscription Status:")
            print(f"   Plan: {subscription.get('plan')}")
            print(f"   Status: {subscription.get('status')}")
            print(f"   Start Date: {subscription.get('start_date')}")
            print(f"   End Date: {subscription.get('end_date')}")
            print(f"   Payment ID: {subscription.get('payment_id')}")
            
            # Check if user is marked as premium
            if subscription.get('plan') == 'premium':
                print("✅ User successfully upgraded to premium!")
                return True
            else:
                print("❌ User subscription not properly updated")
                return False
        else:
            print(f"❌ Failed to verify subscription: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error verifying subscription: {e}")
        return False

def main():
    """Run the complete integration test"""
    print("🚀 PathWise Subscription Service Integration Test")
    print("=" * 50)
    
    # Test 1: API Connection
    if not test_api_connection():
        print("\n❌ Cannot proceed - subscription service is not running")
        print("Please start the service with: start_subscription_service.bat")
        return
    
    print()
    
    # Test 2: Get Plans
    if not test_get_plans():
        return
    
    print()
    
    # Test 3: Get User Subscription (creates free plan)
    if not test_get_user_subscription():
        return
    
    print()
    
    # Test 4: Create Order
    order = test_create_order()
    if not order:
        return
    
    print()
    
    # Test 5: Process Payment
    if not test_process_payment():
        return
    
    print()
    
    # Test 6: Check Feature Access
    print("🔍 Checking feature access after payment:")
    test_feature_access()
    
    print()
    
    # Test 7: Verify Subscription Update
    if test_verify_subscription_update():
        print("\n🎉 All tests passed! Payment system is working correctly.")
    else:
        print("\n❌ Some tests failed. Check the logs above.")

if __name__ == "__main__":
    main()
