@echo off
echo ========================================
echo Employee Attrition Prediction System
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and add it to your PATH
    pause
    exit /b 1
)

echo [1/8] Python version check...
python --version

REM Check if we're in the right directory
if not exist "mysite\manage.py" (
    echo ERROR: manage.py not found in mysite directory
    echo Please run this script from the project root directory
    pause
    exit /b 1
)

echo [2/8] Installing/upgrading pip...
python -m pip install --upgrade pip

echo [3/8] Installing required packages...
if exist "requirements.txt" (
    pip install -r requirements.txt
) else (
    echo Installing basic Django packages...
    pip install django pandas scikit-learn numpy matplotlib seaborn joblib
)

echo [4/8] Navigating to Django project...
cd mysite

echo [5/8] Running database migrations...
python manage.py makemigrations
python manage.py migrate

echo [6/8] Loading Pakistani employee data...
python manage.py load_pakistani_data

echo [7/8] Training ML model...
python manage.py train_model

echo [8/8] Creating superuser (optional)...
echo.
set /p create_superuser="Do you want to create a superuser account? (y/n): "
if /i "%create_superuser%"=="y" (
    python manage.py createsuperuser
)

echo.
echo ========================================
echo Setup Complete! Starting Django Server
echo ========================================
echo.
echo The application will be available at:
echo http://127.0.0.1:8000/
echo.
echo Available URLs:
echo - Dashboard: http://127.0.0.1:8000/
echo - Analytics: http://127.0.0.1:8000/analytics/
echo - Predict: http://127.0.0.1:8000/predict/
echo - Employee List: http://127.0.0.1:8000/employees/
echo - Admin Panel: http://127.0.0.1:8000/admin/
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

REM Start the Django development server
python manage.py runserver

echo.
echo Server stopped. Press any key to exit...
pause >nul