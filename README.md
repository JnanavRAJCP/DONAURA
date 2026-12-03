# 🎉 DONAURA - Donation Management Platform

A comprehensive donation management platform that connects donors with verified NGOs for transparent and impactful giving.

## ✨ Features

- 🔐 **Multi-role Authentication** (Admin, NGO, Donor)
- 🎯 **Campaign Management** with goal tracking
- 💰 **Secure Donation Processing** with Razorpay
- 🧾 **Tax Receipt Generation** (80G compliant)
- 📊 **Admin Dashboard** with analytics
- 🌐 **Social Feed** for community engagement
- ❓ **Comprehensive FAQ** system
- 📱 **Responsive Design** for all devices

## 🚀 Quick Start

### Option 1: Use the Startup Script (Recommended)
```bash
python start_donaura.py
```

### Option 2: Manual Start
1. **Start Backend:**
   ```bash
   cd Backend
   python manage.py runserver
   ```

2. **Start Frontend:**
   ```bash
   npm run dev
   ```

3. **Open Application:**
   - Visit: http://localhost:5173/
   - Login with provided credentials

## 🔑 Test Credentials

### Admin User
- **Username:** `admin`
- **Password:** `admin123`
- **Access:** Full system access

### NGO User  
- **Username:** `jnanav_foundation`
- **Password:** `ngo123`
- **Access:** Campaign creation

### Donor User
- **Username:** `donor_user`
- **Password:** `donor123`
- **Access:** Browse & donate

## 🏗️ Tech Stack

### Frontend
- React 18 + Vite
- Tailwind CSS
- Framer Motion
- React Router

### Backend
- Django + REST Framework
- PostgreSQL/SQLite
- Razorpay Integration
- Email OTP System

## 📋 Project Structure

```
donaura/
├── src/                    # React frontend
│   ├── components/         # UI components
│   ├── pages/             # Application pages
│   ├── contexts/          # React contexts
│   └── utils/             # Utilities
├── Backend/               # Django backend
│   ├── api/              # Main API app
│   ├── backend/          # Django settings
│   └── utils/            # Backend utilities
└── sample_documents/     # Test documents
```

## 🌐 Application URLs

- **Main App:** http://localhost:5173/
- **Login:** http://localhost:5173/login
- **Admin Dashboard:** http://localhost:5173/dashboard
- **API:** http://localhost:8000/api/

## 📊 Current Data

- **Users:** 11 (Admin, NGO, Donors)
- **Campaigns:** 3 active campaigns
- **Donations:** 9 sample donations
- **Categories:** Education, Health, Food Security

## 🎯 Key Features Walkthrough

### For Donors
1. Browse verified campaigns
2. Make secure donations
3. Get instant tax receipts
4. Track donation history

### For NGOs
1. Create fundraising campaigns
2. Upload verification documents
3. Track donations and progress
4. Manage campaign updates

### For Admins
1. Verify NGO applications
2. Monitor all campaigns
3. View comprehensive analytics
4. Manage user accounts

## 🔧 Development

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm or yarn

### Setup
1. Clone the repository
2. Install backend dependencies: `pip install -r Backend/requirements.txt`
3. Install frontend dependencies: `npm install`
4. Run migrations: `cd Backend && python manage.py migrate`
5. Start development servers (see Quick Start)

## 📝 Documentation

- **Project Completion:** See `PROJECT_COMPLETION_SUMMARY.md`
- **API Documentation:** Available at `/api/` endpoints
- **User Guides:** Built-in FAQ system

## 🎊 Status

✅ **COMPLETE** - Ready for production deployment!

---

**Built with ❤️ for transparent and impactful giving**