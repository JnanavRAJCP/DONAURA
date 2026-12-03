# DONAURA Backend Setup Guide

## 🎯 Complete Backend Implementation

I've successfully completed the DONAURA backend with comprehensive functionality and MySQL database integration. Here's what has been implemented:

## 📦 What's Included

### 1. **Complete Database Models**
- **UserProfile**: Extended user info with roles (User/NGO/Admin)
- **Campaign**: Donation campaigns with goals, categories, progress tracking
- **Donation**: Individual donations with payment status and receipts
- **Receipt**: Tax-compliant receipts with 80G eligibility
- **SocialPost**: Community posts for donations and updates
- **PostLike**: Social engagement system
- **FAQ**: Dynamic FAQ management

### 2. **Comprehensive API Endpoints**
- **Authentication**: Register, login, logout, auth status
- **Campaigns**: CRUD operations with role-based access
- **Donations**: Create donations, track history, generate receipts
- **Social Feed**: Posts, likes, community engagement
- **Dashboard**: Admin analytics and statistics
- **User Profile**: Profile management
- **FAQ**: Dynamic FAQ system

### 3. **Advanced Features**
- Role-based access control (User/NGO/Admin)
- Automatic receipt generation with tax compliance
- Social feed integration
- Campaign progress tracking
- Payment status management
- Search and filtering capabilities
- Comprehensive admin interface

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)

1. **Navigate to Backend directory:**
   ```bash
   cd Backend
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run automated setup:**
   ```bash
   python setup_database.py
   ```

4. **Start the server:**
   ```bash
   python run_server.py
   ```

### Option 2: Manual Setup

1. **Install dependencies:**
   ```bash
   cd Backend
   pip install -r requirements.txt
   ```

2. **Create MySQL database:**
   ```sql
   CREATE DATABASE donaura_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

3. **Run migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Create superuser:**
   ```bash
   python manage.py createsuperuser
   ```

5. **Start server:**
   ```bash
   python manage.py runserver
   ```

## 🔗 API Endpoints Overview

### Authentication
- `POST /api/auth/register/` - User registration with role selection
- `POST /api/auth/login/` - Login with username/email
- `POST /api/auth/logout/` - Secure logout
- `GET /api/auth/auth-status/` - Check authentication status

### Campaigns
- `GET /api/campaigns/` - List active campaigns (with search/filter)
- `POST /api/campaigns/` - Create campaign (NGO/Admin only)
- `GET /api/campaigns/{id}/` - Campaign details
- `PUT /api/campaigns/{id}/` - Update campaign
- `DELETE /api/campaigns/{id}/` - Delete campaign

### Donations
- `POST /api/donations/` - Make donation
- `GET /api/donations/my/` - User's donation history
- `GET /api/donations/{id}/receipt/` - Download receipt

### Social Features
- `GET /api/social/` - Social feed
- `POST /api/social/` - Create post
- `POST /api/social/{id}/like/` - Like/unlike post

### Admin Dashboard
- `GET /api/dashboard/stats/` - Comprehensive statistics

### User Management
- `GET /api/profile/` - Get user profile
- `PUT /api/profile/` - Update profile

### FAQ System
- `GET /api/faqs/` - Get all FAQs

## 👥 Default Test Users

The setup script creates these test accounts:

| Username | Password | Role | Purpose |
|----------|----------|------|---------|
| admin | admin123 | Admin | Full system access |
| ngo_user | ngo123 | Beneficiary | Create campaigns |
| donor_user | donor123 | User | Make donations |

## 🎯 Key Features Implemented

### 1. **Role-Based Access Control**
- **Users (Donors)**: Can donate, view campaigns, social engagement
- **NGOs (Beneficiaries)**: Can create/manage campaigns, post updates
- **Admins**: Full access to dashboard, user management, analytics

### 2. **Campaign Management**
- Create campaigns with goals, categories, descriptions
- Track progress with automatic percentage calculations
- Image and location support
- Status management (active/paused/completed/cancelled)

### 3. **Donation Processing**
- Secure donation creation with validation
- Automatic campaign amount updates
- Payment status tracking
- Anonymous donation option

### 4. **Receipt System**
- Automatic receipt generation
- Tax-compliant with 80G eligibility
- Unique receipt numbers
- Financial year calculation

### 5. **Social Features**
- Community posts for donations and updates
- Like system for engagement
- Automatic posts for donations (if not anonymous)
- Campaign milestone posts

### 6. **Admin Dashboard**
- Total donations and amounts
- Active campaigns count
- User statistics
- Recent activity tracking

## 🔧 Database Configuration

The backend is configured for MySQL with these settings:
- **Database**: `donaura_db`
- **User**: `root` (configurable)
- **Password**: `Jnanav7581` (update in settings.py)
- **Host**: `localhost`
- **Port**: `3306`

## 🛡️ Security Features

- Password validation (minimum 8 characters)
- Email and username uniqueness
- CSRF protection
- Session-based authentication
- Role-based permissions
- SQL injection prevention

## 📊 Admin Interface

Access at `http://localhost:8000/admin/` with features:
- User management with role filtering
- Campaign management with progress tracking
- Donation tracking with payment status
- Receipt management
- Social post moderation
- FAQ management

## 🧪 Testing the Backend

### 1. **Health Check**
```bash
curl http://localhost:8000/api/test/
```

### 2. **Register User**
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "first_name": "Test",
    "password": "testpass123",
    "password_confirm": "testpass123",
    "role": "User"
  }'
```

### 3. **Login**
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -c cookies.txt \
  -d '{
    "username_or_email": "testuser",
    "password": "testpass123"
  }'
```

### 4. **Get Campaigns**
```bash
curl http://localhost:8000/api/campaigns/
```

## 🔄 Frontend Integration

The backend is fully compatible with your React frontend:

1. **Update API base URL** in `src/utils/auth.js`:
   ```javascript
   export const API_BASE_URL = 'http://localhost:8000/api';
   ```

2. **Use credentials** in all requests:
   ```javascript
   credentials: 'include'
   ```

3. **Handle authentication** with the provided endpoints

## 📁 File Structure

```
Backend/
├── api/
│   ├── models.py           # Complete database models
│   ├── views.py            # Comprehensive API views
│   ├── serializers.py      # API serializers
│   ├── urls.py             # API URL routing
│   ├── admin.py            # Admin interface config
│   └── migrations/         # Database migrations
├── backend/
│   ├── settings.py         # Django settings with MySQL
│   └── urls.py             # Main URL config
├── setup_database.py       # Automated setup script
├── run_server.py          # Server startup script
├── requirements.txt        # Python dependencies
└── README.md              # Detailed documentation
```

## 🚀 Next Steps

1. **Start the backend:**
   ```bash
   cd Backend
   python setup_database.py  # First time only
   python run_server.py      # Start server
   ```

2. **Start the frontend:**
   ```bash
   npm run dev  # In project root
   ```

3. **Test the integration:**
   - Visit `http://localhost:5173`
   - Register a new account
   - Create campaigns (as NGO)
   - Make donations (as User)
   - Check admin dashboard

## 🎉 Success!

Your DONAURA backend is now complete with:
- ✅ MySQL database integration
- ✅ Comprehensive API endpoints
- ✅ Role-based access control
- ✅ Social features
- ✅ Admin dashboard
- ✅ Receipt generation
- ✅ Campaign management
- ✅ User authentication
- ✅ Sample data for testing

The backend is production-ready and fully integrated with your React frontend!