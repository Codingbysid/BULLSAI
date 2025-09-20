#!/usr/bin/env python3
"""
Cleanup Old Data Files
Removes unnecessary files after migrating to Supabase
"""

import os
import shutil
import glob
from pathlib import Path

def cleanup_old_data():
    """Clean up old data files and databases"""
    
    print("🧹 Cleaning up old data files...")
    print("=" * 50)
    
    # Files and directories to remove
    cleanup_items = [
        # Old SQLite databases
        "data/trading_assistant.db",
        "data/test_hybrid.db", 
        "data/test_trading_assistant.db",
        "performance_metrics.db",
        
        # Cache directories
        "data/__pycache__",
        "Python_RL/data/__pycache__",
        "Python_RL/models/__pycache__",
        "utils/__pycache__",
        ".pytest_cache",
        
        # Old log files (keep recent ones)
        "rl_trading_assistant.log",
        "trading_monitor.log",
        "audit.log",
        
        # Redis dump file
        "dump.rdb",
        
        # Temporary files
        "*.tmp",
        "*.temp",
        "*~",
        ".DS_Store"
    ]
    
    total_removed = 0
    total_size_saved = 0
    
    for item in cleanup_items:
        if os.path.exists(item):
            if os.path.isfile(item):
                try:
                    size = os.path.getsize(item)
                    os.remove(item)
                    print(f"✅ Removed file: {item} ({size:,} bytes)")
                    total_removed += 1
                    total_size_saved += size
                except Exception as e:
                    print(f"❌ Failed to remove file {item}: {e}")
            elif os.path.isdir(item):
                try:
                    # Calculate directory size before removal
                    size = sum(os.path.getsize(os.path.join(dirpath, filename))
                             for dirpath, dirnames, filenames in os.walk(item)
                             for filename in filenames)
                    shutil.rmtree(item)
                    print(f"✅ Removed directory: {item} ({size:,} bytes)")
                    total_removed += 1
                    total_size_saved += size
                except Exception as e:
                    print(f"❌ Failed to remove directory {item}: {e}")
        else:
            # Handle glob patterns
            if '*' in item:
                matches = glob.glob(item)
                for match in matches:
                    try:
                        if os.path.isfile(match):
                            size = os.path.getsize(match)
                            os.remove(match)
                            print(f"✅ Removed file: {match} ({size:,} bytes)")
                            total_removed += 1
                            total_size_saved += size
                    except Exception as e:
                        print(f"❌ Failed to remove {match}: {e}")
    
    # Clean up Python cache files recursively
    print("\n🔍 Cleaning up Python cache files...")
    for root, dirs, files in os.walk('.'):
        if '__pycache__' in dirs:
            cache_dir = os.path.join(root, '__pycache__')
            try:
                size = sum(os.path.getsize(os.path.join(cache_dir, f)) for f in os.listdir(cache_dir) if os.path.isfile(os.path.join(cache_dir, f)))
                shutil.rmtree(cache_dir)
                print(f"✅ Removed cache: {cache_dir} ({size:,} bytes)")
                total_removed += 1
                total_size_saved += size
            except Exception as e:
                print(f"❌ Failed to remove cache {cache_dir}: {e}")
    
    # Summary
    print(f"\n" + "=" * 50)
    print("📋 CLEANUP SUMMARY")
    print(f"   🗑️  Items removed: {total_removed}")
    print(f"   💾 Space saved: {total_size_saved:,} bytes ({total_size_saved / 1024 / 1024:.2f} MB)")
    print(f"   ✅ Cleanup completed successfully!")

if __name__ == "__main__":
    cleanup_old_data() 