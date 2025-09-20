#!/usr/bin/env python3
"""
Supabase Setup Script for AI Trading Platform
Helps users configure Supabase database and environment variables
"""

import os
import sys
import json
import requests
from typing import Dict, Any, Optional
import subprocess
import sqlite3
from pathlib import Path

def print_banner():
    """Print setup banner"""
    print("=" * 60)
    print("🚀 AI Trading Platform - Supabase Setup")
    print("=" * 60)
    print()

def check_supabase_credentials() -> Dict[str, str]:
    """Check for existing Supabase credentials"""
    credentials = {}
    
    # Check environment variables
    supabase_url = os.getenv('SUPABASE_URL')
    supabase_anon_key = os.getenv('NEXT_PUBLIC_SUPABASE_ANON_KEY')
    supabase_service_key = os.getenv('SUPABASE_SERVICE_ROLE_KEY')
    
    if supabase_url:
        credentials['url'] = supabase_url
        print("✅ Found SUPABASE_URL in environment")
    else:
        print("❌ SUPABASE_URL not found in environment")
    
    if supabase_anon_key:
        credentials['anon_key'] = supabase_anon_key
        print("✅ Found NEXT_PUBLIC_SUPABASE_ANON_KEY in environment")
    else:
        print("❌ NEXT_PUBLIC_SUPABASE_ANON_KEY not found in environment")
    
    if supabase_service_key:
        credentials['service_key'] = supabase_service_key
        print("✅ Found SUPABASE_SERVICE_ROLE_KEY in environment")
    else:
        print("❌ SUPABASE_SERVICE_ROLE_KEY not found in environment")
    
    return credentials

def create_env_file(credentials: Dict[str, str]) -> bool:
    """Create or update .env file with Supabase credentials"""
    env_file = Path('.env')
    
    # Read existing .env file if it exists
    existing_vars = {}
    if env_file.exists():
        with open(env_file, 'r') as f:
            for line in f:
                if '=' in line:
                    key, value = line.strip().split('=', 1)
                    existing_vars[key] = value
    
    # Update with Supabase credentials
    if credentials.get('url'):
        existing_vars['SUPABASE_URL'] = credentials['url']
    if credentials.get('anon_key'):
        existing_vars['NEXT_PUBLIC_SUPABASE_ANON_KEY'] = credentials['anon_key']
    if credentials.get('service_key'):
        existing_vars['SUPABASE_SERVICE_ROLE_KEY'] = credentials['service_key']
    
    # Write updated .env file
    try:
        with open(env_file, 'w') as f:
            for key, value in existing_vars.items():
                f.write(f"{key}={value}\n")
        print(f"✅ Updated {env_file} with Supabase credentials")
        return True
    except Exception as e:
        print(f"❌ Failed to update {env_file}: {e}")
        return False

def test_supabase_connection(credentials: Dict[str, str]) -> bool:
    """Test connection to Supabase"""
    if not credentials.get('url') or not credentials.get('anon_key'):
        print("❌ Missing Supabase credentials for connection test")
        return False
    
    try:
        # Test basic connection
        headers = {
            'apikey': credentials['anon_key'],
            'Authorization': f'Bearer {credentials["anon_key"]}'
        }
        
        response = requests.get(
            f"{credentials['url']}/rest/v1/",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            print("✅ Successfully connected to Supabase")
            return True
        else:
            print(f"❌ Failed to connect to Supabase: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Connection test failed: {e}")
        return False

def install_supabase_dependencies() -> bool:
    """Install Supabase Python client"""
    try:
        print("📦 Installing Supabase Python client...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'supabase>=2.0.0'], 
                      check=True, capture_output=True)
        print("✅ Supabase Python client installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install Supabase client: {e}")
        return False

def create_supabase_schema(credentials: Dict[str, str]) -> bool:
    """Create database schema in Supabase"""
    if not credentials.get('url') or not credentials.get('service_key'):
        print("❌ Missing Supabase credentials for schema creation")
        return False
    
    try:
        # Read schema file
        schema_file = Path('supabase_schema.sql')
        if not schema_file.exists():
            print("❌ supabase_schema.sql not found")
            return False
        
        with open(schema_file, 'r') as f:
            schema_sql = f.read()
        
        print("📋 Creating database schema...")
        
        # Split schema into individual statements
        statements = [stmt.strip() for stmt in schema_sql.split(';') if stmt.strip()]
        
        headers = {
            'apikey': credentials['service_key'],
            'Authorization': f'Bearer {credentials["service_key"]}',
            'Content-Type': 'application/json',
            'Prefer': 'return=minimal'
        }
        
        success_count = 0
        for i, statement in enumerate(statements):
            if statement:
                try:
                    response = requests.post(
                        f"{credentials['url']}/rest/v1/rpc/exec_sql",
                        headers=headers,
                        json={'sql': statement},
                        timeout=30
                    )
                    
                    if response.status_code in [200, 201]:
                        success_count += 1
                    else:
                        print(f"⚠️  Statement {i+1} failed: {response.status_code}")
                        
                except Exception as e:
                    print(f"⚠️  Statement {i+1} failed: {e}")
        
        print(f"✅ Schema creation completed: {success_count}/{len(statements)} statements successful")
        return success_count > 0
        
    except Exception as e:
        print(f"❌ Schema creation failed: {e}")
        return False

def migrate_existing_data(credentials: Dict[str, str]) -> bool:
    """Migrate existing data to Supabase"""
    print("🔄 Checking for existing data to migrate...")
    
    # Check for existing SQLite database
    sqlite_db = Path('data/trading_assistant.db')
    if not sqlite_db.exists():
        print("ℹ️  No existing SQLite database found")
        return True
    
    try:
        # Connect to SQLite database
        conn = sqlite3.connect(sqlite_db)
        cursor = conn.cursor()
        
        # Get existing data
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        if not tables:
            print("ℹ️  No existing data found in SQLite database")
            return True
        
        print(f"📊 Found {len(tables)} tables in existing database")
        
        # For now, just inform about migration
        print("ℹ️  Data migration feature coming soon!")
        print("   You can manually migrate data using the Supabase dashboard")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Failed to check existing data: {e}")
        return False

def setup_frontend_environment() -> bool:
    """Setup frontend environment variables"""
    frontend_env = Path('trading-platform/frontend/.env.local')
    
    try:
        # Read existing frontend env
        existing_vars = {}
        if frontend_env.exists():
            with open(frontend_env, 'r') as f:
                for line in f:
                    if '=' in line:
                        key, value = line.strip().split('=', 1)
                        existing_vars[key] = value
        
        # Add Supabase variables
        supabase_url = os.getenv('SUPABASE_URL')
        supabase_anon_key = os.getenv('NEXT_PUBLIC_SUPABASE_ANON_KEY')
        
        if supabase_url:
            existing_vars['NEXT_PUBLIC_SUPABASE_URL'] = supabase_url
        if supabase_anon_key:
            existing_vars['NEXT_PUBLIC_SUPABASE_ANON_KEY'] = supabase_anon_key
        
        # Write frontend env file
        with open(frontend_env, 'w') as f:
            for key, value in existing_vars.items():
                f.write(f"{key}={value}\n")
        
        print(f"✅ Updated {frontend_env} with Supabase credentials")
        return True
        
    except Exception as e:
        print(f"❌ Failed to update frontend environment: {e}")
        return False

def main():
    """Main setup function"""
    print_banner()
    
    print("🔍 Checking Supabase configuration...")
    credentials = check_supabase_credentials()
    
    if not credentials:
        print("\n❌ No Supabase credentials found!")
        print("\n📋 To set up Supabase:")
        print("1. Create a project at https://supabase.com")
        print("2. Get your project URL and API keys")
        print("3. Set environment variables:")
        print("   - SUPABASE_URL")
        print("   - NEXT_PUBLIC_SUPABASE_ANON_KEY")
        print("   - SUPABASE_SERVICE_ROLE_KEY")
        print("\n4. Run this script again")
        return False
    
    print(f"\n✅ Found {len(credentials)} Supabase credentials")
    
    # Install dependencies
    if not install_supabase_dependencies():
        return False
    
    # Update environment files
    if not create_env_file(credentials):
        return False
    
    if not setup_frontend_environment():
        return False
    
    # Test connection
    if not test_supabase_connection(credentials):
        print("\n⚠️  Connection test failed. Please check your credentials.")
        return False
    
    # Create schema
    print("\n🗄️  Setting up database schema...")
    if not create_supabase_schema(credentials):
        print("\n⚠️  Schema creation failed. You may need to run the SQL manually in Supabase dashboard.")
    
    # Migrate existing data
    migrate_existing_data(credentials)
    
    print("\n🎉 Supabase setup completed!")
    print("\n📋 Next steps:")
    print("1. Start your trading platform: ./start_website.sh")
    print("2. Check the Supabase dashboard for your data")
    print("3. Monitor logs for any database errors")
    print("\n🔗 Useful links:")
    print("- Supabase Dashboard: https://supabase.com/dashboard")
    print("- Database Schema: supabase_schema.sql")
    print("- API Documentation: https://supabase.com/docs")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 