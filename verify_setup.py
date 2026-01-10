"""Quick verification script to check if setup is correct"""
import sys
from pathlib import Path

def check_imports():
    """Check if all required modules can be imported"""
    print("Checking imports...")
    try:
        import streamlit
        print("✓ streamlit")
    except ImportError as e:
        print(f"✗ streamlit: {e}")
        return False
    
    try:
        import pandas
        print("✓ pandas")
    except ImportError as e:
        print(f"✗ pandas: {e}")
        return False
    
    try:
        import bcrypt
        print("✓ bcrypt")
    except ImportError as e:
        print(f"✗ bcrypt: {e}")
        return False
    
    try:
        from src.movie_recs.frontend.config import DATABASE_PATH, MOVIES_DATASET_PATH, TMDB_DATASET_PATH
        print("✓ config")
    except ImportError as e:
        print(f"✗ config: {e}")
        return False
    
    return True

def check_structure():
    """Check if project structure is correct"""
    print("\nChecking project structure...")
    required_dirs = [
        "src/movie_recs/frontend",
        "src/movie_recs/frontend/pages",
        "src/movie_recs/frontend/components",
        "src/movie_recs/frontend/utils",
        "src/movie_recs/frontend/database",
        "pages",
        "data",
        ".streamlit",
    ]
    
    all_exist = True
    for dir_path in required_dirs:
        if Path(dir_path).exists():
            print(f"✓ {dir_path}")
        else:
            print(f"✗ {dir_path} (missing)")
            all_exist = False
    
    return all_exist

def check_files():
    """Check if required files exist"""
    print("\nChecking required files...")
    required_files = [
        "streamlit_app.py",
        "src/movie_recs/frontend/config.py",
        "src/movie_recs/frontend/database/schema.py",
        "src/movie_recs/frontend/utils/auth.py",
        "pages/01_Home.py",
        ".streamlit/config.toml",
    ]
    
    all_exist = True
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✓ {file_path}")
        else:
            print(f"✗ {file_path} (missing)")
            all_exist = False
    
    return all_exist

def check_data():
    """Check if data files exist"""
    print("\nChecking data files...")
    from src.movie_recs.frontend.config import MOVIES_DATASET_PATH, TMDB_DATASET_PATH
    
    data_ok = True
    if MOVIES_DATASET_PATH.exists():
        print(f"✓ {MOVIES_DATASET_PATH}")
    else:
        print(f"⚠ {MOVIES_DATASET_PATH} (not found - app will work but no movie data)")
        data_ok = False
    
    if TMDB_DATASET_PATH.exists():
        print(f"✓ {TMDB_DATASET_PATH}")
    else:
        print(f"⚠ {TMDB_DATASET_PATH} (not found - app will work but no movie data)")
        data_ok = False
    
    return data_ok

def main():
    """Run all checks"""
    print("=" * 50)
    print("Movie Recommender - Setup Verification")
    print("=" * 50)
    
    imports_ok = check_imports()
    structure_ok = check_structure()
    files_ok = check_files()
    data_ok = check_data()
    
    print("\n" + "=" * 50)
    print("Summary:")
    print(f"  Imports: {'✓' if imports_ok else '✗'}")
    print(f"  Structure: {'✓' if structure_ok else '✗'}")
    print(f"  Files: {'✓' if files_ok else '✗'}")
    print(f"  Data: {'✓' if data_ok else '⚠ (optional)'}")
    print("=" * 50)
    
    if imports_ok and structure_ok and files_ok:
        print("\n✓ Setup looks good! You can run: streamlit run streamlit_app.py")
        return 0
    else:
        print("\n✗ Some issues found. Please fix them before running the app.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

