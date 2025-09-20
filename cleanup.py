#!/usr/bin/env python3
"""
Cleanup Script for AI Trading Platform
Safely removes unnecessary files while preserving essential application files
"""

import os
import shutil
import glob
from pathlib import Path
from typing import List, Set

class CodebaseCleaner:
    """Clean up unnecessary files from the codebase"""
    
    def __init__(self):
        self.removed_files = []
        self.removed_dirs = []
        self.preserved_files = []
        
        # Files to ALWAYS preserve
        self.essential_files = {
            # Application files
            'app.py', 'main.py', 'requirements.txt', 'package.json',
            'Dockerfile', 'docker-compose.yml', 'entrypoint.sh',
            
            # Configuration files
            '.env', '.env.local', '.env.production', 'production.env',
            'config.py', 'production_config.py',
            
            # Documentation
            'README.md', 'DEPLOYMENT_GUIDE.md', 'SECURITY_AND_PIPELINES.md',
            'MODELS.md', 'SUPABASE_INTEGRATION.md',
            
            # Database and schemas
            'supabase_schema.sql', '*.db', '*.sqlite',
            
            # Security and monitoring
            'security_middleware.py', 'monitoring.py', 'security_audit.py',
            
            # Frontend essentials
            'next.config.js', 'tailwind.config.js', 'tsconfig.json',
            'postcss.config.js', 'jest.config.js',
            
            # Model files
            '*.keras', '*.pkl', '*.h5', '*.json',
            
            # Data files
            '*.csv', '*.xls', '*.xlsx'
        }
        
        # Directories to ALWAYS preserve
        self.essential_dirs = {
            'trading-platform/', 'src/', 'components/', 'utils/',
            'models/', 'data/', 'Python_RL/', 'frontend/', 'backend/',
            'trading-platform/frontend/', 'trading-platform/backend/',
            'trading-platform/frontend/src/', 'trading-platform/frontend/src/app/',
            'trading-platform/frontend/src/components/', 'trading-platform/frontend/src/lib/',
            'trading-platform/frontend/src/utils/'
        }
        
        # Files to remove
        self.files_to_remove = {
            # Cache and temporary files
            '*.pyc', '__pycache__', '*.log', '.DS_Store', '*.tmp', '*.bak',
            '*.swp', '*.swo', '*~', '.pytest_cache', '.coverage',
            
            # IDE and editor files
            '.vscode/', '.idea/', '*.sublime-*',
            
            # OS generated files
            'Thumbs.db', '.Spotlight-V100', '.Trashes', 'ehthumbs.db',
            
            # Node modules (can be reinstalled)
            'node_modules/', 'npm-debug.log*', 'yarn-debug.log*', 'yarn-error.log*',
            
            # Build artifacts
            'dist/', 'build/', '.next/', 'out/', '*.tgz', '*.tar.gz',
            
            # Test artifacts
            'htmlcov/', '.tox/', '.cache', 'nosetests.xml', 'coverage.xml',
            
            # Large log files
            'rl_trading_assistant.log', 'audit.log', 'trading_monitor.log',
            
            # Temporary files
            'dump.rdb', '*.rdb', '*.aof'
        }
    
    def cleanup(self, dry_run: bool = True) -> dict:
        """Clean up unnecessary files"""
        print("🧹 Starting Codebase Cleanup...")
        print(f"Mode: {'DRY RUN' if dry_run else 'ACTUAL CLEANUP'}")
        print("=" * 50)
        
        # Find and categorize files
        all_files = self._find_all_files()
        files_to_remove = self._identify_files_to_remove(all_files)
        dirs_to_remove = self._identify_dirs_to_remove()
        
        # Remove files
        for file_path in files_to_remove:
            if not dry_run:
                try:
                    os.remove(file_path)
                    self.removed_files.append(file_path)
                    print(f"🗑️  Removed file: {file_path}")
                except Exception as e:
                    print(f"❌ Failed to remove {file_path}: {e}")
            else:
                print(f"🗑️  Would remove file: {file_path}")
        
        # Remove directories
        for dir_path in dirs_to_remove:
            if not dry_run:
                try:
                    shutil.rmtree(dir_path)
                    self.removed_dirs.append(dir_path)
                    print(f"🗑️  Removed directory: {dir_path}")
                except Exception as e:
                    print(f"❌ Failed to remove {dir_path}: {e}")
            else:
                print(f"🗑️  Would remove directory: {dir_path}")
                self.removed_dirs.append(dir_path)
        
        # Generate report
        report = {
            'dry_run': dry_run,
            'files_removed': len(self.removed_files),
            'dirs_removed': len(self.removed_dirs),
            'total_space_saved': self._calculate_space_saved(),
            'removed_files': self.removed_files,
            'removed_dirs': self.removed_dirs
        }
        
        self._print_report(report)
        return report
    
    def _find_all_files(self) -> Set[str]:
        """Find all files in the codebase"""
        all_files = set()
        for root, dirs, files in os.walk('.'):
            # Skip .venv and .git
            if '.venv' in root or '.git' in root:
                continue
            
            for file in files:
                file_path = os.path.join(root, file)
                all_files.add(file_path)
        
        return all_files
    
    def _identify_files_to_remove(self, all_files: Set[str]) -> List[str]:
        """Identify files that can be safely removed"""
        files_to_remove = []
        
        for file_path in all_files:
            file_name = os.path.basename(file_path)
            
            # Check if file matches patterns to remove
            should_remove = False
            for pattern in self.files_to_remove:
                if self._matches_pattern(file_name, pattern):
                    should_remove = True
                    break
            
            # Check if file is essential (should NOT remove)
            is_essential = False
            for pattern in self.essential_files:
                if self._matches_pattern(file_name, pattern):
                    is_essential = True
                    break
            
            # Also check if file is in essential directories
            for essential_dir in self.essential_dirs:
                if essential_dir in file_path:
                    is_essential = True
                    break
            
            if should_remove and not is_essential:
                files_to_remove.append(file_path)
        
        return files_to_remove
    
    def _identify_dirs_to_remove(self) -> List[str]:
        """Identify directories that can be safely removed"""
        dirs_to_remove = []
        
        for root, dirs, files in os.walk('.'):
            # Skip .venv and .git
            if '.venv' in root or '.git' in root:
                continue
            
            for dir_name in dirs:
                dir_path = os.path.join(root, dir_name)
                
                # Check if directory should be removed
                should_remove = False
                for pattern in self.files_to_remove:
                    if self._matches_pattern(dir_name, pattern):
                        should_remove = True
                        break
                
                # Check if directory is essential
                is_essential = False
                for essential_dir in self.essential_dirs:
                    if essential_dir in dir_path or dir_path.endswith(essential_dir.rstrip('/')):
                        is_essential = True
                        break
                
                if should_remove and not is_essential:
                    dirs_to_remove.append(dir_path)
        
        return dirs_to_remove
    
    def _matches_pattern(self, filename: str, pattern: str) -> bool:
        """Check if filename matches pattern"""
        if pattern.endswith('/'):
            return filename == pattern.rstrip('/')
        elif pattern.startswith('*'):
            return filename.endswith(pattern[1:])
        elif pattern.endswith('*'):
            return filename.startswith(pattern[:-1])
        else:
            return filename == pattern
    
    def _calculate_space_saved(self) -> int:
        """Calculate total space saved in bytes"""
        total_size = 0
        
        for file_path in self.removed_files:
            try:
                total_size += os.path.getsize(file_path)
            except:
                pass
        
        for dir_path in self.removed_dirs:
            try:
                for root, dirs, files in os.walk(dir_path):
                    for file in files:
                        file_path = os.path.join(root, file)
                        total_size += os.path.getsize(file_path)
            except:
                pass
        
        return total_size
    
    def _print_report(self, report: dict):
        """Print cleanup report"""
        print("\n" + "=" * 50)
        print("📊 CLEANUP REPORT")
        print("=" * 50)
        
        mode = "DRY RUN" if report['dry_run'] else "ACTUAL CLEANUP"
        print(f"Mode: {mode}")
        print(f"Files removed: {report['files_removed']}")
        print(f"Directories removed: {report['dirs_removed']}")
        
        space_saved = report['total_space_saved']
        if space_saved > 1024 * 1024:
            print(f"Space saved: {space_saved / (1024 * 1024):.2f} MB")
        elif space_saved > 1024:
            print(f"Space saved: {space_saved / 1024:.2f} KB")
        else:
            print(f"Space saved: {space_saved} bytes")
        
        if not report['dry_run']:
            print("\n✅ Cleanup completed successfully!")
        else:
            print("\n🔍 This was a dry run. Run with dry_run=False to actually clean up.")

def main():
    """Run cleanup"""
    cleaner = CodebaseCleaner()
    
    # First run: dry run to see what would be removed
    print("🔍 Running dry run to see what would be cleaned up...")
    report = cleaner.cleanup(dry_run=True)
    
    if report['files_removed'] > 0 or report['dirs_removed'] > 0:
        print(f"\nFound {report['files_removed']} files and {report['dirs_removed']} directories to remove.")
        
        response = input("\nDo you want to proceed with the actual cleanup? (y/N): ")
        if response.lower() in ['y', 'yes']:
            print("\n🧹 Proceeding with actual cleanup...")
            cleaner.cleanup(dry_run=False)
        else:
            print("❌ Cleanup cancelled.")
    else:
        print("✨ No unnecessary files found! Your codebase is already clean.")

if __name__ == "__main__":
    main() 