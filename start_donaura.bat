@echo off
echo 🚀 Starting DONAURA Platform...
echo ===============================
echo 📋 This will open two command windows:
echo    1. Backend Server (Django) - Port 8000
echo    2. Frontend Server (Vite) - Port 5173
echo.
echo ⚠️  Keep both windows open while using the application
echo 🛑 Close both windows to stop the servers
echo.
pause

echo 🔧 Starting Backend Server...
start "DONAURA Backend" cmd /k "cd Backend && python manage.py migrate && python manage.py runserver"

timeout /t 3 /nobreak > nul

echo 🎨 Starting Frontend Server...
start "DONAURA Frontend" cmd /k "npm install && npm run dev"

echo.
echo ✅ Both servers are starting...
echo 🌐 Frontend will be available at: http://localhost:5173
echo 🔧 Backend API will be available at: http://localhost:8000
echo 👑 Admin panel will be available at: http://localhost:8000/admin
echo.
echo 👥 Test Accounts:
echo    Admin: admin / admin123
echo    NGO: testngo / ngo123
echo    Donor: testdonor / donor123
echo.
pause