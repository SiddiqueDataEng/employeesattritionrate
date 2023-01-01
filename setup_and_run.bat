@echo off
setlocal enabledelayedexpansion

echo ========================================
echo Employee Attrition Prediction System
echo Advanced Setup and Run Script
echo ========================================
echo.

:menu
echo Please select an option:
echo 1. Full Setup and Run (First time setup)
echo 2. Quick Run (Skip setup, just run server)
echo 3. Reset Database and Retrain Model
echo 4. Install Dependencies Only
echo 5. Run Tests
echo 6. Collect Static Files
echo 7. Exit
echo.
set /p choice="Enter your choice (1-7): "

if "%choice%"=="1" goto full_setup
if "%choice%"=="2" goto quick_run
if "%choice%"=="3" goto reset_db
if "%choice%"=="4" goto install_deps
if "%choice%"=="5" goto run_tests
if "%choice%"=="6" goto collect_static
if "%choice%"=="7" goto exit
echo Invalid choice. Please try again.
goto menu

:full_setup
echo.
echo ========================================
echo FULL SETUP AND RUN
echo ========================================
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and add it to your PATH
    pause
    goto menu
)

echo [✓] Python version check...
python --version

REM Check directory structure
if not exist "mysite\manage.py" (
    echo ERROR: manage.py not found in mysite directory
    echo Please run this script from the project root directory
    pause
    goto menu
)

echo [✓] Project structure verified

REM Install dependencies
echo.
echo [1/7] Installing/upgrading pip...
python -m pip install --upgrade pip

echo [2/7] Installing required packages...
if exist "requirements.txt" (
    pip install -r requirements.txt
) else (
    echo Installing essential packages...
    pip install django pandas scikit-learn numpy matplotlib seaborn joblib pillow
)

cd mysite

echo [3/7] Running database migrations...
python manage.py makemigrations
python manage.py migrate

echo [4/7] Loading Pakistani employee data...
python manage.py load_pakistani_data

echo [5/7] Training ML model...
python manage.py train_model

echo [6/7] Collecting static files...
python manage.py collectstatic --noinput

echo [7/7] Creating superuser (optional)...
echo.
set /p create_superuser="Create superuser account? (y/n): "
if /i "%create_superuser%"=="y" (
    python manage.py createsuperuser
)

goto start_server

:quick_run
echo.
echo ========================================
echo QUICK RUN
echo ========================================
echo.
cd mysite
goto start_server

:reset_db
echo.
echo ========================================
echo RESET DATABASE AND RETRAIN MODEL
echo ========================================
echo.
cd mysite

echo [1/5] Removing existing database...
if exist "db.sqlite3" del db.sqlite3

echo [2/5] Creating fresh migrations...
python manage.py makemigrations
python manage.py migrate

echo [3/5] Loading Pakistani employee data...
python manage.py load_pakistani_data

echo [4/5] Training new ML model...
python manage.py train_model

echo [5/5] Database reset complete!
echo.
set /p run_server="Start server now? (y/n): "
if /i "%run_server%"=="y" goto start_server
goto menu

:install_deps
echo.
echo ========================================
echo INSTALL DEPENDENCIES
echo ========================================
echo.

python -m pip install --upgrade pip

if exist "requirements.txt" (
    pip install -r requirements.txt
) else (
    pip install django pandas scikit-learn numpy matplotlib seaborn joblib pillow
)

echo Dependencies installed successfully!
pause
goto menu

:run_tests
echo.
echo ========================================
echo RUNNING TESTS
echo ========================================
echo.
cd mysite
python manage.py test
echo.
echo Tests completed!
pause
goto menu

:collect_static
echo.
echo ========================================
echo COLLECT STATIC FILES
echo ========================================
echo.
cd mysite
python manage.py collectstatic
echo.
echo Static files collected!
pause
goto menu

:start_server
echo.
echo ========================================
echo STARTING DJANGO SERVER
echo ========================================
echo.
echo Server will be available at:
echo.
echo 🌐 Main URLs:
echo   • Dashboard:     http://127.0.0.1:8000/
echo   • Analytics:     http://127.0.0.1:8000/analytics/
echo   • Predict:       http://127.0.0.1:8000/predict/
echo   • Employee List: http://127.0.0.1:8000/employees/
echo   • Admin Panel:   http://127.0.0.1:8000/admin/
echo.
echo 📊 Features Available:
echo   • Employee attrition prediction
echo   • Advanced analytics dashboard
echo   • Interactive charts and reports
echo   • ML model performance metrics
echo   • Employee data management
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

python manage.py runserver

echo.
echo Server stopped.
set /p return_menu="Return to menu? (y/n): "
if /i "%return_menu%"=="y" (
    cd ..
    goto menu
)
goto exit

:exit
echo.
echo Thank you for using Employee Attrition Prediction System!
echo.
pause
exit /b 0