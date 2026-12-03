#!/usr/bin/env python
"""
Simple script to run the DONAURA Django development server
"""

import os
import sys
import subprocess

def main():
    """Run the Django development server"""
    
    # Change to the Backend directory
    backend_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(backend_dir)
    
    print("🚀 Starting DONAURA Backend Server...")
    print("=" * 50)
    
    try:
        # Check if migrations are needed
        print("📋 Checking for pending migrations...")
        result = subprocess.run([sys.executable, 'manage.py', 'showmigrations', '--plan'], 
                              capture_output=True, text=True)
        
        if '[ ]' in result.stdout:
            print("⚠️  Pending migrations detected. Running migrations...")
            subprocess.run([sys.executable, 'manage.py', 'migrate'], check=True)
            print("✅ Migrations completed")
        else:
            print("✅ No pending migrations")
        
        # Start the development server
        print("\n🌐 Starting development server...")
        print("   Backend URL: http://localhost:8000")
        print("   API Base URL: http://localhost:8000/api/")
        print("   Admin Panel: http://localhost:8000/admin/")
        print("\n📋 Available endpoints:")
        print("   • GET  /api/test/ - API health check")
        print("   • POST /api/auth/register/ - User registration")
        print("   • POST /api/auth/login/ - User login")
        print("   • GET  /api/campaigns/ - List campaigns")
        print("   • GET  /api/faqs/ - Get FAQs")
        print("\n🛑 Press Ctrl+C to stop the server")
        print("=" * 50)
        
        # Run the server
        subprocess.run([sys.executable, 'manage.py', 'runserver', '8000'], check=True)
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running server: {e}")
        print("\n💡 Troubleshooting tips:")
        print("   1. Make sure MySQL is running")
        print("   2. Check database credentials in settings.py")
        print("   3. Run: python setup_database.py")
        return 1
    
    except KeyboardInterrupt:
        print("\n\n🛑 Server stopped by user")
        return 0
    
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(main())