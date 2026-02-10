#!/usr/bin/env python
"""
Script to reset the database by deleting db.sqlite3 and recreating migrations.
"""
import os
import sys
import time
import shutil

def reset_database():
    """Delete database and migration files to start fresh."""
    
    # Delete database file
    db_file = 'db.sqlite3'
    if os.path.exists(db_file):
        try:
            os.remove(db_file)
            print(f"✓ Deleted {db_file}")
        except PermissionError:
            print(f"✗ Cannot delete {db_file} - file is locked by another process")
            print("  Please close any applications that might be using the database")
            print("  (e.g., DB Browser, VS Code extensions, etc.)")
            sys.exit(1)
    else:
        print(f"✓ {db_file} does not exist")
    
    # Delete migration files (except __init__.py)
    migrations_dir = 'kalolsavam/migrations'
    if os.path.exists(migrations_dir):
        for file in os.listdir(migrations_dir):
            if file.endswith('.py') and file != '__init__.py':
                file_path = os.path.join(migrations_dir, file)
                os.remove(file_path)
                print(f"✓ Deleted {file_path}")
        
        # Delete __pycache__
        pycache_dir = os.path.join(migrations_dir, '__pycache__')
        if os.path.exists(pycache_dir):
            shutil.rmtree(pycache_dir)
            print(f"✓ Deleted {pycache_dir}")
    
    print("\n✓ Database reset complete!")
    print("\nNext steps:")
    print("  1. Run: python manage.py makemigrations")
    print("  2. Run: python manage.py migrate")

if __name__ == '__main__':
    reset_database()
