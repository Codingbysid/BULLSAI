#!/usr/bin/env python3
"""
Profile Manager
Manages multiple portfolio profiles for the RL Trading Assistant
Allows users to save and switch between 3 different profiles
"""

import json
import os
import shutil
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
import getpass

from utils.logger import get_logger

@dataclass
class Profile:
    """Portfolio profile data structure"""
    name: str
    description: str
    created_date: str
    last_modified: str
    portfolio_data: Dict
    risk_tolerance: str = "moderate"
    trading_style: str = "balanced"
    investment_goals: Optional[List[str]] = None
    
    def __post_init__(self):
        if self.investment_goals is None:
            self.investment_goals = ["long_term_growth"]

class ProfileManager:
    """Manages multiple portfolio profiles"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.profiles_dir = "data/profiles"
        self.current_profile = None
        self.max_profiles = 3
        
        # Create profiles directory if it doesn't exist
        os.makedirs(self.profiles_dir, exist_ok=True)
        
        self.logger.info("Profile Manager initialized")
    
    def create_profile(self, name: str, description: str = "", portfolio_data: Optional[Dict] = None) -> bool:
        """Create a new profile"""
        try:
            # Check if we already have max profiles
            existing_profiles = self.get_profile_names()
            if len(existing_profiles) >= self.max_profiles:
                self.logger.error(f"Cannot create profile. Maximum of {self.max_profiles} profiles allowed.")
                return False
            
            # Validate profile name
            if not name or name.strip() == "":
                self.logger.error("Profile name cannot be empty")
                return False
            
            if name in existing_profiles:
                self.logger.error(f"Profile '{name}' already exists")
                return False
            
            # Create profile data
            profile = Profile(
                name=name.strip(),
                description=description.strip(),
                created_date=datetime.now().isoformat(),
                last_modified=datetime.now().isoformat(),
                portfolio_data=portfolio_data or self._get_default_portfolio(),
                risk_tolerance="moderate",
                trading_style="balanced",
                investment_goals=["long_term_growth"]
            )
            
            # Save profile
            self._save_profile(profile)
            
            self.logger.info(f"Profile '{name}' created successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error creating profile: {str(e)}")
            return False
    
    def load_profile(self, name: str) -> bool:
        """Load a profile and set it as current"""
        try:
            profile_path = os.path.join(self.profiles_dir, f"{name}.json")
            
            if not os.path.exists(profile_path):
                self.logger.error(f"Profile '{name}' not found")
                return False
            
            # Load profile data
            with open(profile_path, 'r') as f:
                profile_data = json.load(f)
            
            # Create profile object
            profile = Profile(**profile_data)
            
            # Save current profile data to main portfolio file
            self._save_portfolio_data(profile.portfolio_data)
            
            # Update current profile
            self.current_profile = profile
            
            self.logger.info(f"Profile '{name}' loaded successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error loading profile: {str(e)}")
            return False
    
    def save_current_profile(self, name: Optional[str] = None) -> bool:
        """Save current portfolio state to a profile"""
        try:
            # Load current portfolio data
            portfolio_file = "data/personal_portfolio.json"
            if not os.path.exists(portfolio_file):
                self.logger.error("No current portfolio data found")
                return False
            
            with open(portfolio_file, 'r') as f:
                current_portfolio = json.load(f)
            
            # If no name provided, use current profile name or ask user
            if not name:
                if self.current_profile:
                    name = self.current_profile.name
                else:
                    name = input("Enter profile name to save: ").strip()
                    if not name:
                        self.logger.error("Profile name required")
                        return False
            
            # Check if profile exists
            profile_path = os.path.join(self.profiles_dir, f"{name}.json")
            
            if os.path.exists(profile_path):
                # Update existing profile
                with open(profile_path, 'r') as f:
                    profile_data = json.load(f)
                
                profile_data['portfolio_data'] = current_portfolio
                profile_data['last_modified'] = datetime.now().isoformat()
                
                with open(profile_path, 'w') as f:
                    json.dump(profile_data, f, indent=2)
                
                self.logger.info(f"Profile '{name}' updated successfully")
            else:
                # Create new profile
                profile = Profile(
                    name=name,
                    description=f"Profile created on {datetime.now().strftime('%Y-%m-%d')}",
                    created_date=datetime.now().isoformat(),
                    last_modified=datetime.now().isoformat(),
                    portfolio_data=current_portfolio
                )
                
                self._save_profile(profile)
                self.logger.info(f"Profile '{name}' created and saved successfully")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving profile: {str(e)}")
            return False
    
    def delete_profile(self, name: str) -> bool:
        """Delete a profile"""
        try:
            profile_path = os.path.join(self.profiles_dir, f"{name}.json")
            
            if not os.path.exists(profile_path):
                self.logger.error(f"Profile '{name}' not found")
                return False
            
            # Confirm deletion
            confirm = input(f"Are you sure you want to delete profile '{name}'? (y/n): ").lower()
            if confirm != 'y':
                self.logger.info("Profile deletion cancelled")
                return False
            
            # Delete profile file
            os.remove(profile_path)
            
            # If this was the current profile, clear it
            if self.current_profile and self.current_profile.name == name:
                self.current_profile = None
            
            self.logger.info(f"Profile '{name}' deleted successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error deleting profile: {str(e)}")
            return False
    
    def list_profiles(self) -> List[Dict]:
        """List all available profiles"""
        profiles = []
        
        try:
            for filename in os.listdir(self.profiles_dir):
                if filename.endswith('.json'):
                    profile_path = os.path.join(self.profiles_dir, filename)
                    
                    with open(profile_path, 'r') as f:
                        profile_data = json.load(f)
                    
                    # Add profile info
                    profile_info = {
                        'name': profile_data['name'],
                        'description': profile_data.get('description', ''),
                        'created_date': profile_data['created_date'],
                        'last_modified': profile_data['last_modified'],
                        'risk_tolerance': profile_data.get('risk_tolerance', 'moderate'),
                        'trading_style': profile_data.get('trading_style', 'balanced'),
                        'portfolio_summary': self._get_portfolio_summary(profile_data['portfolio_data'])
                    }
                    
                    profiles.append(profile_info)
            
            # Sort by last modified date
            profiles.sort(key=lambda x: x['last_modified'], reverse=True)
            
        except Exception as e:
            self.logger.error(f"Error listing profiles: {str(e)}")
        
        return profiles
    
    def get_profile_names(self) -> List[str]:
        """Get list of profile names"""
        profiles = self.list_profiles()
        return [p['name'] for p in profiles]
    
    def get_current_profile(self) -> Optional[Profile]:
        """Get current profile"""
        return self.current_profile
    
    def setup_interactive_profile(self) -> bool:
        """Interactive profile setup"""
        print("🎯 Profile Setup")
        print("=" * 50)
        
        # Check existing profiles
        existing_profiles = self.list_profiles()
        
        if existing_profiles:
            print(f"📁 Found {len(existing_profiles)} existing profile(s):")
            for profile in existing_profiles:
                print(f"   • {profile['name']}: {profile['description']}")
                print(f"     Last modified: {profile['last_modified'][:10]}")
                print(f"     Portfolio value: ${profile['portfolio_summary']['total_value']:,.2f}")
            print()
        
        # Ask user what they want to do
        print("Options:")
        print("1. Create new profile")
        print("2. Load existing profile")
        print("3. Save current portfolio as profile")
        print("4. Delete profile")
        print("5. Exit")
        
        choice = input("\nSelect an option (1-5): ").strip()
        
        if choice == '1':
            return self._create_profile_interactive()
        elif choice == '2':
            return self._load_profile_interactive()
        elif choice == '3':
            return self._save_profile_interactive()
        elif choice == '4':
            return self._delete_profile_interactive()
        elif choice == '5':
            print("Goodbye!")
            return True
        else:
            print("Invalid option. Please try again.")
            return False
    
    def _create_profile_interactive(self) -> bool:
        """Interactive profile creation"""
        print("\n📝 Create New Profile")
        print("-" * 30)
        
        # Get profile name
        while True:
            name = input("Enter profile name: ").strip()
            if not name:
                print("Profile name cannot be empty")
                continue
            
            if name in self.get_profile_names():
                print(f"Profile '{name}' already exists. Please choose a different name.")
                continue
            
            break
        
        # Get description
        description = input("Enter profile description (optional): ").strip()
        
        # Get portfolio data
        print("\n📊 Portfolio Setup")
        print("You can either:")
        print("1. Use current portfolio data (if available)")
        print("2. Create new portfolio data")
        print("3. Use default portfolio")
        
        portfolio_choice = input("Select option (1-3): ").strip()
        
        portfolio_data = None
        if portfolio_choice == '1':
            # Use current portfolio
            portfolio_file = "data/personal_portfolio.json"
            if os.path.exists(portfolio_file):
                with open(portfolio_file, 'r') as f:
                    portfolio_data = json.load(f)
                print("✅ Using current portfolio data")
            else:
                print("❌ No current portfolio found. Using default.")
                portfolio_data = self._get_default_portfolio()
        elif portfolio_choice == '2':
            # Create new portfolio
            portfolio_data = self._create_portfolio_interactive()
        else:
            # Use default
            portfolio_data = self._get_default_portfolio()
            print("✅ Using default portfolio")
        
        # Create profile
        success = self.create_profile(name, description, portfolio_data)
        
        if success:
            print(f"✅ Profile '{name}' created successfully!")
            return True
        else:
            print("❌ Failed to create profile")
            return False
    
    def _load_profile_interactive(self) -> bool:
        """Interactive profile loading"""
        profiles = self.list_profiles()
        
        if not profiles:
            print("❌ No profiles found. Create a profile first.")
            return False
        
        print("\n📁 Available Profiles:")
        for i, profile in enumerate(profiles, 1):
            print(f"{i}. {profile['name']}: {profile['description']}")
            print(f"   Portfolio value: ${profile['portfolio_summary']['total_value']:,.2f}")
            print(f"   Last modified: {profile['last_modified'][:10]}")
        
        try:
            choice = int(input(f"\nSelect profile to load (1-{len(profiles)}): "))
            if 1 <= choice <= len(profiles):
                selected_profile = profiles[choice - 1]
                success = self.load_profile(selected_profile['name'])
                
                if success:
                    print(f"✅ Profile '{selected_profile['name']}' loaded successfully!")
                    return True
                else:
                    print("❌ Failed to load profile")
                    return False
            else:
                print("Invalid selection")
                return False
        except ValueError:
            print("Invalid input. Please enter a number.")
            return False
    
    def _save_profile_interactive(self) -> bool:
        """Interactive profile saving"""
        print("\n💾 Save Current Portfolio as Profile")
        print("-" * 40)
        
        # Check if current portfolio exists
        portfolio_file = "data/personal_portfolio.json"
        if not os.path.exists(portfolio_file):
            print("❌ No current portfolio data found")
            return False
        
        # Get profile name
        name = input("Enter profile name: ").strip()
        if not name:
            print("Profile name cannot be empty")
            return False
        
        success = self.save_current_profile(name)
        
        if success:
            print(f"✅ Portfolio saved as profile '{name}' successfully!")
            return True
        else:
            print("❌ Failed to save profile")
            return False
    
    def _delete_profile_interactive(self) -> bool:
        """Interactive profile deletion"""
        profiles = self.list_profiles()
        
        if not profiles:
            print("❌ No profiles found to delete.")
            return False
        
        print("\n🗑️ Available Profiles to Delete:")
        for i, profile in enumerate(profiles, 1):
            print(f"{i}. {profile['name']}: {profile['description']}")
        
        try:
            choice = int(input(f"\nSelect profile to delete (1-{len(profiles)}): "))
            if 1 <= choice <= len(profiles):
                selected_profile = profiles[choice - 1]
                success = self.delete_profile(selected_profile['name'])
                return success
            else:
                print("Invalid selection")
                return False
        except ValueError:
            print("Invalid input. Please enter a number.")
            return False
    
    def _create_portfolio_interactive(self) -> Dict:
        """Interactive portfolio creation"""
        print("\n📊 Create New Portfolio")
        print("-" * 30)
        
        # Get free cash
        try:
            free_cash = float(input("Enter free cash amount: $"))
        except ValueError:
            print("Invalid amount. Using $0.")
            free_cash = 0.0
        
        # Get positions
        positions = []
        print("\n📈 Enter positions (press Enter when done):")
        
        while True:
            ticker = input("\nEnter ticker symbol (or press Enter to finish): ").strip().upper()
            if not ticker:
                break
            
            try:
                total_invested = float(input(f"Total amount invested in {ticker}: $"))
                shares = float(input(f"Number of shares in {ticker}: "))
                avg_cost = float(input(f"Average cost per share for {ticker}: $"))
                current_profit = float(input(f"Current profit/loss for {ticker}: $"))
                
                position = {
                    'ticker': ticker,
                    'total_invested': total_invested,
                    'shares': shares,
                    'average_cost': avg_cost,
                    'current_profit': current_profit,
                    'purchase_date': datetime.now().isoformat()
                }
                
                positions.append(position)
                print(f"✅ Added {ticker} position")
                
            except ValueError:
                print(f"Invalid input for {ticker}. Skipping this position.")
                continue
        
        # Calculate totals
        total_invested = sum(pos['total_invested'] for pos in positions)
        total_profit = sum(pos['current_profit'] for pos in positions)
        total_portfolio_value = free_cash + total_invested + total_profit
        
        portfolio_data = {
            'free_cash': free_cash,
            'positions': positions,
            'summary': {
                'total_invested': total_invested,
                'total_profit': total_profit,
                'total_portfolio_value': total_portfolio_value,
                'setup_date': datetime.now().isoformat(),
                'position_count': len(positions)
            }
        }
        
        return portfolio_data
    
    def _get_default_portfolio(self) -> Dict:
        """Get default portfolio data"""
        return {
            'free_cash': 10000.0,
            'positions': [],
            'summary': {
                'total_invested': 0.0,
                'total_profit': 0.0,
                'total_portfolio_value': 10000.0,
                'setup_date': datetime.now().isoformat(),
                'position_count': 0
            }
        }
    
    def _get_portfolio_summary(self, portfolio_data: Dict) -> Dict:
        """Get portfolio summary for display"""
        summary = portfolio_data.get('summary', {})
        return {
            'total_value': summary.get('total_portfolio_value', 0),
            'free_cash': portfolio_data.get('free_cash', 0),
            'total_invested': summary.get('total_invested', 0),
            'total_profit': summary.get('total_profit', 0),
            'position_count': summary.get('position_count', 0)
        }
    
    def _save_profile(self, profile: Profile):
        """Save profile to file"""
        profile_path = os.path.join(self.profiles_dir, f"{profile.name}.json")
        
        with open(profile_path, 'w') as f:
            json.dump(asdict(profile), f, indent=2)
        
        # Set secure permissions
        os.chmod(profile_path, 0o600)
    
    def _save_portfolio_data(self, portfolio_data: Dict):
        """Save portfolio data to main portfolio file"""
        portfolio_file = "data/personal_portfolio.json"
        
        # Create data directory if it doesn't exist
        os.makedirs('data', exist_ok=True)
        
        with open(portfolio_file, 'w') as f:
            json.dump(portfolio_data, f, indent=2)
        
        # Set secure permissions
        os.chmod(portfolio_file, 0o600)

    def get_user_preferences(self, user_id=None):
        """Return user preferences for the given user_id (stub: returns empty dict)."""
        return {}  # You can expand this to return real preferences if needed

def main():
    """Main function for profile management"""
    print("🎯 RL Trading Assistant - Profile Manager")
    print("=" * 60)
    
    profile_manager = ProfileManager()
    
    while True:
        try:
            success = profile_manager.setup_interactive_profile()
            if success:
                break
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"An error occurred: {str(e)}")
            break

if __name__ == "__main__":
    main()
