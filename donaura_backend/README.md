# Donaura Backend - Django Authentication API

A Django REST API backend for user authentication with MySQL database integration and email notifications.

## Features

- 🔐 User Registration with email validation
- 🔑 User Login with username or email
- 📧 Welcome email notifications using Gmail SMTP
- 🗃️ MySQL database integration
- 🌐 CORS enabled for frontend integration
- 👤 User profile management
- 🛡️ Session-based authentication

## API Endpoints

Base URL: `http://localhost:8000/api/auth/`

### 1. User Registration
**POST** `/api/auth/register/`

Register a new user and automatically send a welcome email.

**Request Body:**
```json
{
    "username": "john_doe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "password": "securepassword123",
    "password_confirm": "securepassword123",
    "phone_number": "1234567890"
}
```

**Response (Success - 201):**
```json
{
    "success": true,
    "message": "User registered successfully!",
    "user": {
        "id": 1,
        "username": "john_doe",
        "email": "john@example.com",
        "first_name": "John",
        "last_name": "Doe",
        "date_joined": "2025-09-28T20:56:00Z",
        "profile": {
            "username": "john_doe",
            "email": "john@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "full_name": "John Doe",
            "phone_number": "1234567890",
            "date_of_birth": null,
            "created_at": "2025-09-28T20:56:00Z"
        }
    },
    "email_sent": true
}
```

### 2. User Login
**POST** `/api/auth/login/`

Login with username or email address.

**Request Body:**
```json
{
    "username_or_email": "john_doe",
    "password": "securepassword123"
}
```

**Response (Success - 200):**
```json
{
    "success": true,
    "message": "Login successful!",
    "user": {
        "id": 1,
        "username": "john_doe",
        "email": "john@example.com",
        "first_name": "John",
        "last_name": "Doe",
        "date_joined": "2025-09-28T20:56:00Z",
        "profile": {
            "username": "john_doe",
            "email": "john@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "full_name": "John Doe",
            "phone_number": "1234567890",
            "date_of_birth": null,
            "created_at": "2025-09-28T20:56:00Z"
        }
    }
}
```

### 3. User Logout
**POST** `/api/auth/logout/`

Logout the current authenticated user.

**Response (Success - 200):**
```json
{
    "success": true,
    "message": "Logout successful!"
}
```

### 4. Get User Profile
**GET** `/api/auth/profile/`

Get the current authenticated user's profile.

**Response (Success - 200):**
```json
{
    "success": true,
    "user": {
        "id": 1,
        "username": "john_doe",
        "email": "john@example.com",
        "first_name": "John",
        "last_name": "Doe",
        "date_joined": "2025-09-28T20:56:00Z",
        "profile": {
            "username": "john_doe",
            "email": "john@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "full_name": "John Doe",
            "phone_number": "1234567890",
            "date_of_birth": null,
            "created_at": "2025-09-28T20:56:00Z"
        }
    }
}
```

### 5. Check Authentication Status
**GET** `/api/auth/auth-status/`

Check if the current session is authenticated.

**Response (Success - 200):**
```json
{
    "authenticated": true,
    "user": {
        "id": 1,
        "username": "john_doe",
        "email": "john@example.com",
        "first_name": "John",
        "last_name": "Doe",
        "date_joined": "2025-09-28T20:56:00Z",
        "profile": {
            "username": "john_doe",
            "email": "john@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "full_name": "John Doe",
            "phone_number": "1234567890",
            "date_of_birth": null,
            "created_at": "2025-09-28T20:56:00Z"
        }
    }
}
```

## Setup Instructions

### Prerequisites
- Python 3.8+
- MySQL Server
- Gmail account for SMTP (optional)

### Installation

1. **Install Dependencies:**
   ```bash
   pip install Django mysqlclient django-cors-headers djangorestframework
   ```

2. **Database Setup:**
   ```bash
   # Create MySQL database
   mysql -u root -p -e "CREATE DATABASE donaura_db;"
   
   # Run migrations
   python manage.py makemigrations
   python manage.py migrate
   ```

3. **Email Configuration:**
   Update `donaura_backend/settings.py` with your Gmail credentials:
   ```python
   EMAIL_HOST_USER = 'your-email@gmail.com'
   EMAIL_HOST_PASSWORD = 'your-app-password'  # Gmail App Password
   DEFAULT_FROM_EMAIL = 'Donaura <your-email@gmail.com>'
   ```

4. **Start Development Server:**
   ```bash
   python manage.py runserver 8000
   ```

### Database Configuration

The application is configured to connect to MySQL with the following settings:
- **Database Name:** donaura_db
- **Username:** root
- **Password:** Jnanav7581
- **Host:** localhost
- **Port:** 3306

## Testing the API

You can test the API using tools like:
- **Postman**
- **curl**
- **httpie**
- **Your React frontend**

### Example curl commands:

**Register a new user:**
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "first_name": "Test",
    "last_name": "User",
    "password": "testpassword123",
    "password_confirm": "testpassword123",
    "phone_number": "1234567890"
  }'
```

**Login:**
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username_or_email": "testuser",
    "password": "testpassword123"
  }'
```

## Frontend Integration

### CORS Configuration
The backend is configured to accept requests from:
- `http://localhost:3000` (React default)
- `http://127.0.0.1:3000`

### Session Authentication
The API uses Django's session authentication, so make sure to:
1. Include credentials in your requests
2. Handle the session cookie properly
3. Use the `/api/auth/auth-status/` endpoint to check authentication state

### Example React Integration

```javascript
// Registration
const register = async (userData) => {
  const response = await fetch('http://localhost:8000/api/auth/register/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    credentials: 'include',
    body: JSON.stringify(userData),
  });
  return response.json();
};

// Login
const login = async (credentials) => {
  const response = await fetch('http://localhost:8000/api/auth/login/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    credentials: 'include',
    body: JSON.stringify(credentials),
  });
  return response.json();
};

// Check auth status
const checkAuthStatus = async () => {
  const response = await fetch('http://localhost:8000/api/auth/auth-status/', {
    credentials: 'include',
  });
  return response.json();
};
```

## Security Features

- Password validation (minimum 8 characters)
- Email uniqueness validation
- Username uniqueness validation
- CSRF protection
- Session-based authentication
- Secure password hashing

## Project Structure

```
donaura_backend/
├── donaura_backend/
│   ├── __init__.py
│   ├── settings.py          # Main settings with MySQL & email config
│   ├── urls.py             # Main URL configuration
│   ├── wsgi.py
│   └── asgi.py
├── authentication/
│   ├── __init__.py
│   ├── models.py           # UserProfile model
│   ├── serializers.py      # API serializers
│   ├── views.py            # Authentication views
│   ├── urls.py             # Authentication URLs
│   ├── email_utils.py      # Email functionality
│   └── migrations/
├── manage.py
└── README.md
```

## Email Template

The welcome email includes:
- 🎉 Welcome message with user's name
- 📋 List of platform features
- 🎨 Beautiful HTML styling with gradient header
- 📱 Mobile-friendly responsive design
- 📄 Plain text fallback

## Support

For questions or issues, please contact the development team or create an issue in the project repository.

---
**Donaura Backend** - Making charitable giving simple, transparent, and meaningful. 🌍✨