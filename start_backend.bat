@echo off
echo 🚀 Starting DONAURA Backend Server...
echo =====================================
cd Backend
echo 📋 Checking for migrations...
python manage.py migrate
echo 🌐 Starting Django server on http://localhost:8000
echo 🛑 Press Ctrl+C to stop the server
echo =====================================
python manage.py runserver
pause