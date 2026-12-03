#!/usr/bin/env python3
"""
DONAURA - Quick Start Script
This script helps you start the complete DONAURA application quickly.
"""

import os
import sys
import subprocess
import time
import webbrowser
from pathlib import Path

def print_banner():
    """Print the application banner"""
    print("=" * 60)
    print("🎉 DONAURA - Donation Management Platform 🎉")
    print("=" * 60)
    print("Starting your complete donation management system...")
    print()

def check_requirements():
    """Check if required dependencies are available"""
    print("📋 Checking requirements...")
    
    # Check if Backend directory exists
    if not os.path.exists('Backend'):
        print("❌ Backend directory not found!")
        return False
    
    # Check if package.json exists
    if not os.path.exists('package.json'):
        print("❌ Frontend package.json not found!")
        return False
    
    # Check if node_modules exists
    if not os.path.exists('node_modules'):
        print("⚠️  Node modules not found. Installing...")
        try:
            subprocess.run(['npm', 'install'], check=True)
            print("✅ Node modules installed successfully!")
        except subprocess.CalledProcessError:
            print("❌ Failed to install node modules!")
            return False
    
    print("✅ All requirements satisfied!")
    return True

def start_backend():
    """Start the Django backend server"""
    print("\n🚀 Starting Django backend server...")
    
    try:
        # Change to Backend directory and start server
        backend_process = subprocess.Popen(
            [sys.executable, 'manage.py', 'runserver'],
            cwd='Backend',
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait a moment for server to start
        time.sleep(3)
        
        # Check if process is still running
        if backend_process.poll() is None:
            print("✅ Backend server started successfully on http://localhost:8000/")
            return backend_process
        else:
            print("❌ Failed to start backend server!")
            return None
            
    except Exception as e:
        print(f"❌ Error starting backend: {e}")
        return None

def start_frontend():
    """Start the React frontend development server"""
    print("\n🎨 Starting React frontend server...")
    
    try:
        # Start frontend development server
        frontend_process = subprocess.Popen(
            ['npm', 'run', 'dev'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait a moment for server to start
        time.sleep(5)
        
        # Check if process is still running
        if frontend_process.poll() is None:
            print("✅ Frontend server started successfully on http://localhost:5173/")
            return frontend_process
        else:
            print("❌ Failed to start frontend server!")
            return None
            
    except Exception as e:
        print(f"❌ Error starting frontend: {e}")
        return None

def show_credentials():
    """Display user credentials for testing"""
    print("\n" + "=" * 60)
    print("🔑 USER CREDENTIALS FOR TESTING")
    print("=" * 60)
    
    credentials = [
        {
            "role": "Admin User",
            "username": "admin",
            "password": "admin123",
            "access": "Full system access, NGO verification, dashboard"
        },
        {
            "role": "NGO User",
            "username": "jnanav_foundation", 
            "password": "ngo123",
            "access": "Campaign creation, donation management"
        },
        {
            "role": "Donor User",
            "username": "donor_user",
            "password": "donor123", 
            "access": "Browse campaigns, make donations"
        }
    ]
    
    for cred in credentials:
        print(f"\n{cred['role']}:")
        print(f"  Username: {cred['username']}")
        print(f"  Password: {cred['password']}")
        print(f"  Access: {cred['access']}")

def show_urls():
    """Display important application URLs"""
    print("\n" + "=" * 60)
    print("🌐 APPLICATION URLS")
    print("=" * 60)
    
    urls = [
        ("Main Application", "http://localhost:5173/"),
        ("Login Page", "http://localhost:5173/login"),
        ("Admin Dashboard", "http://localhost:5173/dashboard"),
        ("NGO Verification", "http://localhost:5173/ngo-verification"),
        ("Campaigns", "http://localhost:5173/campaigns"),
        ("Donate", "http://localhost:5173/donate"),
        ("Backend API", "http://localhost:8000/api/"),
        ("Django Admin", "http://localhost:8000/admin/")
    ]
    
    for name, url in urls:
        print(f"  {name}: {url}")

def main():
    """Main function to start the application"""
    print_banner()
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Requirements check failed. Please fix the issues above.")
        return
    
    # Start backend server
    backend_process = start_backend()
    if not backend_process:
        print("\n❌ Failed to start backend. Please check for errors.")
        return
    
    # Start frontend server
    frontend_process = start_frontend()
    if not frontend_process:
        print("\n❌ Failed to start frontend. Please check for errors.")
        if backend_process:
            backend_process.terminate()
        return
    
    # Show credentials and URLs
    show_credentials()
    show_urls()
    
    print("\n" + "=" * 60)
    print("🎊 DONAURA IS NOW RUNNING! 🎊")
    print("=" * 60)
    print("\n📖 Quick Start Guide:")
    print("1. Open http://localhost:5173/ in your browser")
    print("2. You'll be redirected to the login page")
    print("3. Use any of the credentials above to login")
    print("4. Explore all the amazing features!")
    print("\n💡 Tip: Start with the admin user to see all features")
    
    # Open browser automatically
    try:
        print("\n🌐 Opening browser automatically...")
        webbrowser.open('http://localhost:5173/')
    except:
        print("⚠️  Could not open browser automatically. Please open manually.")
    
    print("\n⚠️  Press Ctrl+C to stop both servers")
    
    try:
        # Keep the script running
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down servers...")
        if backend_process:
            backend_process.terminate()
        if frontend_process:
            frontend_process.terminate()
        print("✅ Servers stopped successfully!")
        print("👋 Thank you for using DONAURA!")

if __name__ == "__main__":
    main()