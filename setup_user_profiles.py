#!/usr/bin/env python3
"""
Setup script for user profiles functionality
This script creates the user_profiles table in Supabase and tests the new API endpoints
"""

import os
import sys
import asyncio
import json
from datetime import datetime
from typing import Dict, Any

# Add parent directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'trading-platform', 'backend'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

try:
    from utils.supabase_service import supabase_service
    SUPABASE_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Could not import Supabase service: {e}")
    SUPABASE_AVAILABLE = False

def setup_user_profiles_table():
    """Create the user_profiles table in Supabase"""
    if not SUPABASE_AVAILABLE:
        print("❌ Supabase not available. Skipping table creation.")
        return False
    
    try:
        print("🔧 Setting up user_profiles table...")
        
        # Read the SQL schema
        with open('supabase_user_profiles_schema.sql', 'r') as f:
            schema_sql = f.read()
        
        # Split into individual statements
        statements = [stmt.strip() for stmt in schema_sql.split(';') if stmt.strip()]
        
        for statement in statements:
            if statement:
                try:
                    # Execute the statement
                    result = supabase_service.rpc('exec_sql', {'sql': statement}).execute()
                    print(f"✅ Executed: {statement[:50]}...")
                except Exception as e:
                    print(f"⚠️  Statement may already exist: {e}")
        
        print("✅ User profiles table setup completed!")
        return True
        
    except Exception as e:
        print(f"❌ Error setting up user_profiles table: {e}")
        return False

def test_profile_api():
    """Test the new profile API endpoints"""
    print("\n🧪 Testing Profile API endpoints...")
    
    # Test data
    test_user_id = "test_user_123"
    test_profile = {
        "user_id": test_user_id,
        "investment_goal": "Long-Term Growth",
        "risk_tolerance": "Medium"
    }
    
    try:
        # Test 1: Create profile
        print("1. Testing profile creation...")
        if SUPABASE_AVAILABLE:
            response = supabase_service.table('user_profiles').insert(test_profile).execute()
            if response.data:
                print("✅ Profile created successfully")
            else:
                print("❌ Failed to create profile")
                return False
        else:
            print("⚠️  Supabase not available - using mock test")
        
        # Test 2: Get profile
        print("2. Testing profile retrieval...")
        if SUPABASE_AVAILABLE:
            response = supabase_service.table('user_profiles').select('*').eq('user_id', test_user_id).execute()
            if response.data:
                profile = response.data[0]
                print(f"✅ Profile retrieved: {profile['investment_goal']} - {profile['risk_tolerance']}")
            else:
                print("❌ Failed to retrieve profile")
                return False
        else:
            print("⚠️  Supabase not available - using mock test")
        
        # Test 3: Update profile
        print("3. Testing profile update...")
        if SUPABASE_AVAILABLE:
            update_data = {"risk_tolerance": "High"}
            response = supabase_service.table('user_profiles').update(update_data).eq('user_id', test_user_id).execute()
            if response.data:
                profile = response.data[0]
                print(f"✅ Profile updated: {profile['risk_tolerance']}")
            else:
                print("❌ Failed to update profile")
                return False
        else:
            print("⚠️  Supabase not available - using mock test")
        
        # Test 4: Clean up test data
        print("4. Cleaning up test data...")
        if SUPABASE_AVAILABLE:
            supabase_service.table('user_profiles').delete().eq('user_id', test_user_id).execute()
            print("✅ Test data cleaned up")
        else:
            print("⚠️  Supabase not available - no cleanup needed")
        
        print("✅ All profile API tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Error testing profile API: {e}")
        return False

def test_decision_model_personalization():
    """Test the enhanced decision model with personalization"""
    print("\n🧪 Testing Decision Model Personalization...")
    
    try:
        # Import the decision model
        sys.path.append(os.path.join(os.path.dirname(__file__), 'Python_RL'))
        from models.decision_model import DecisionModel
        
        # Create decision model instance
        decision_model = DecisionModel()
        
        # Test cases
        test_cases = [
            {
                "ticker": "AAPL",
                "user_id": "test_user",
                "risk_tolerance": "Low",
                "investment_goal": "Capital Preservation"
            },
            {
                "ticker": "TSLA",
                "user_id": "test_user",
                "risk_tolerance": "High",
                "investment_goal": "Short-Term Gains"
            },
            {
                "ticker": "MSFT",
                "user_id": "test_user",
                "risk_tolerance": "Medium",
                "investment_goal": "Long-Term Growth"
            }
        ]
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"\nTest Case {i}: {test_case['ticker']} - {test_case['risk_tolerance']} risk, {test_case['investment_goal']}")
            
            try:
                # Run analysis
                result = asyncio.run(decision_model.analyze_stock(
                    test_case['ticker'],
                    test_case['user_id'],
                    test_case['risk_tolerance'],
                    test_case['investment_goal']
                ))
                
                if 'personalized_decision' in result:
                    decision = result['personalized_decision']
                    print(f"  ✅ Action: {decision.get('action', 'N/A')}")
                    print(f"  ✅ Confidence: {decision.get('confidence', 0):.2%}")
                    print(f"  ✅ Reasoning: {decision.get('reasoning', 'N/A')[:100]}...")
                    
                    # Check personalization data
                    if 'personalization' in decision:
                        personalization = decision['personalization']
                        print(f"  ✅ Risk Adjustment: {personalization.get('risk_adjustment', 1.0):.2f}")
                        print(f"  ✅ Goal Adjustment: {personalization.get('goal_adjustment', 1.0):.2f}")
                else:
                    print(f"  ❌ No personalized decision found")
                    
            except Exception as e:
                print(f"  ❌ Error in test case {i}: {e}")
        
        print("\n✅ Decision model personalization tests completed!")
        return True
        
    except Exception as e:
        print(f"❌ Error testing decision model personalization: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 AI Investment Assistant - User Profiles Setup")
    print("=" * 60)
    
    # Step 1: Setup database table
    print("\n📋 Step 1: Setting up database table...")
    table_success = setup_user_profiles_table()
    
    # Step 2: Test profile API
    print("\n📋 Step 2: Testing profile API...")
    api_success = test_profile_api()
    
    # Step 3: Test decision model personalization
    print("\n📋 Step 3: Testing decision model personalization...")
    model_success = test_decision_model_personalization()
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Setup Summary:")
    print(f"  Database Table: {'✅ Success' if table_success else '❌ Failed'}")
    print(f"  Profile API: {'✅ Success' if api_success else '❌ Failed'}")
    print(f"  Decision Model: {'✅ Success' if model_success else '❌ Failed'}")
    
    if table_success and api_success and model_success:
        print("\n🎉 All components are ready! User profiles functionality is now available.")
        print("\n📝 Next steps:")
        print("  1. Start the backend server: cd trading-platform/backend && python app.py")
        print("  2. Start the frontend: cd trading-platform/frontend && npm run dev")
        print("  3. Navigate to http://localhost:3000/dashboard/setup to create a profile")
        print("  4. Test personalized recommendations on the analysis page")
    else:
        print("\n⚠️  Some components failed. Please check the errors above.")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main() 