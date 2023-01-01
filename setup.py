#!/usr/bin/env python3
"""
Setup script for Employee Attrition Prediction System - Pakistan Edition
"""

import os
import sys
import subprocess
import django
from pathlib import Path

def run_command(command, description):
    """Run a shell command and handle errors"""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return None

def setup_django_environment():
    """Setup Django environment"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings_enhanced')
    
    # Add the mysite directory to Python path
    mysite_path = Path(__file__).parent / 'mysite'
    sys.path.insert(0, str(mysite_path))
    
    try:
        django.setup()
        return True
    except Exception as e:
        print(f"❌ Django setup failed: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 Setting up Employee Attrition Prediction System - Pakistan Edition")
    print("=" * 70)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    
    # Install dependencies
    if not run_command("pip install -r requirements.txt", "Installing Python dependencies"):
        print("❌ Failed to install dependencies. Please check requirements.txt")
        sys.exit(1)
    
    # Setup Django environment
    if not setup_django_environment():
        sys.exit(1)
    
    # Change to mysite directory for Django commands
    os.chdir('mysite')
    
    # Run migrations
    if not run_command("python manage.py migrate --settings=mysite.settings_enhanced", "Running database migrations"):
        print("❌ Database migration failed")
        sys.exit(1)
    
    # Create superuser (optional)
    print("\n🔐 Creating superuser account...")
    print("You can skip this by pressing Ctrl+C")
    try:
        subprocess.run([
            sys.executable, 'manage.py', 'createsuperuser', 
            '--settings=mysite.settings_enhanced'
        ], check=False)
    except KeyboardInterrupt:
        print("\n⏭️  Skipping superuser creation")
    
    # Load Pakistani dataset
    dataset_path = Path("../pakistani_employee_dataset.csv")
    if dataset_path.exists():
        if run_command(
            f"python manage.py load_pakistani_data --csv-file {dataset_path} --settings=mysite.settings_enhanced",
            "Loading Pakistani employee dataset"
        ):
            print("✅ Dataset loaded successfully")
        else:
            print("⚠️  Dataset loading failed, but you can load it manually later")
    else:
        print("⚠️  Pakistani dataset not found. You can load it manually later.")
    
    # Train ML model
    if run_command(
        "python manage.py train_model --settings=mysite.settings_enhanced",
        "Training machine learning model"
    ):
        print("✅ ML model trained successfully")
    else:
        print("⚠️  Model training failed, but the system will work with default model")
    
    # Collect static files
    if not run_command(
        "python manage.py collectstatic --noinput --settings=mysite.settings_enhanced",
        "Collecting static files"
    ):
        print("⚠️  Static files collection failed")
    
    # Final setup completion
    print("\n" + "=" * 70)
    print("🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Start the development server:")
    print("   cd mysite")
    print("   python manage.py runserver --settings=mysite.settings_enhanced")
    print("\n2. Open your browser and go to:")
    print("   http://127.0.0.1:8000/")
    print("\n3. Admin panel (if you created a superuser):")
    print("   http://127.0.0.1:8000/admin/")
    print("\n4. API documentation:")
    print("   http://127.0.0.1:8000/api/")
    
    print("\n📚 Additional commands:")
    print("• Load sample data: python manage.py load_pakistani_data")
    print("• Train model: python manage.py train_model")
    print("• Run tests: python manage.py test")
    
    print("\n🐳 Docker deployment:")
    print("• docker-compose up --build")
    
    print("\n📖 For more information, see README.md")
    print("=" * 70)

if __name__ == "__main__":
    main()