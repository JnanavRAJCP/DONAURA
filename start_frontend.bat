@echo off
echo 🎨 Starting DONAURA Frontend Server...
echo ======================================
echo 📦 Installing dependencies if needed...
call npm install
echo 🌐 Starting Vite server on http://localhost:5173
echo 🛑 Press Ctrl+C to stop the server
echo ======================================
call npm run dev
pause