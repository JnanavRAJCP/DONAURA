# DONAURA - System Flowcharts
## Donation Management System

---

## Table of Contents
1. [Overall System Architecture](#1-overall-system-architecture)
2. [User Registration & Login Flow](#2-user-registration--login-flow)
3. [NGO Verification Process](#3-ngo-verification-process)
4. [Donation Process Flow](#4-donation-process-flow)
5. [Campaign Creation Flow](#5-campaign-creation-flow)
6. [Admin Dashboard Data Flow](#6-admin-dashboard-data-flow)

---

## 1. Overall System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                            USER                                 │
│                  (Donor / NGO / Admin)                          │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      WEB BROWSER                                │
│              (Chrome, Firefox, Edge)                            │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  FRONTEND (React.js + Vite)                     │
│  ┌──────────┬──────────┬──────────┬──────────┬──────────┐      │
│  │  Login   │Campaigns │ Donate   │  Social  │Dashboard │      │
│  │ Register │   NGO    │ Payment  │   Feed   │  Admin   │      │
│  └──────────┴──────────┴──────────┴──────────┴──────────┘      │
└────────────────────────┬────────────────────────────────────────┘
                         │ HTTP/HTTPS Requests (REST API)
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              BACKEND (Django + REST Framework)                  │
│  ┌──────────┬──────────┬──────────┬──────────┬──────────┐      │
│  │   Auth   │Campaign  │Donation  │   NGO    │Dashboard │      │
│  │   APIs   │  APIs    │  APIs    │Verify API│   APIs   │      │
│  └──────────┴──────────┴──────────┴──────────┴──────────┘      │
└────────────────────────┬────────────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┬────────────────┐
        │                │                │                │
        ▼                ▼                ▼                ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   SQLite     │  │  Razorpay    │  │    Email     │  │    File      │
│   Database   │  │   Payment    │  │   Service    │  │   Storage    │
│              │  │   Gateway    │  │   (SMTP)     │  │   (Media)    │
└──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘
```

### Description:
The system follows a three-tier architecture:
- **Frontend Layer**: React.js-based user interface
- **Backend Layer**: Django REST Framework APIs
- **Data Layer**: SQLite database with external services (Razorpay, Email)

---

## 2. User Registration & Login Flow

```
                        START
                          │
                          ▼
                  ┌───────────────┐
                  │  Select Role  │
                  │  Donor / NGO  │
                  └───────┬───────┘
                          │
                          ▼
                  ┌───────────────┐
                  │ Enter Details │
                  │ - Username    │
                  │ - Email       │
                  │ - Password    │
                  │ - First Name  │
                  └───────┬───────┘
                          │
                          ▼
                  ┌───────────────┐
                  │   NGO Role?   │
                  └───────┬───────┘
                     Yes  │  No
            ┌─────────────┴──────────────┐
            ▼                            ▼
    ┌───────────────┐            ┌───────────────┐
    │ NGO-Specific  │            │  Send OTP to  │
    │    Fields:    │            │     Email     │
    │- Organization │            └───────┬───────┘
    │- Registration │                    │
    │- Website URL  │                    │
    │- Phone Number │                    │
    └───────┬───────┘                    │
            │                            │
            ▼                            │
    ┌───────────────┐                    │
    │ Upload 3 Docs │                    │
    │- Registration │                    │
    │  Certificate  │                    │
    │- PAN Card     │                    │
    │- Tax Exemption│                    │
    └───────┬───────┘                    │
            │                            │
            ▼                            │
    ┌───────────────┐                    │
    │  Send OTP to  │                    │
    │     Email     │                    │
    └───────┬───────┘                    │
            └────────────┬───────────────┘
                         ▼
                  ┌───────────────┐
                  │  Enter 6-Digit│
                  │      OTP      │
                  └───────┬───────┘
                          │
                          ▼
                  ┌───────────────┐
                  │  Verify OTP   │
                  │  (10 min exp) │
                  └───────┬───────┘
                     Yes  │  No
            ┌─────────────┴──────────────┐
            ▼                            ▼
    ┌───────────────┐            ┌───────────────┐
    │Create Account │            │  Show Error   │
    │               │            │  "Invalid OTP"│
    │ If NGO:       │            │  Try Again    │
    │ Status=Pending│            └───────────────┘
    │               │
    │ If Donor:     │
    │ Status=Active │
    └───────┬───────┘
            │
            ▼
    ┌───────────────┐
    │ Move Documents│
    │  from Temp to │
    │   Permanent   │
    │    Storage    │
    └───────┬───────┘
            │
            ▼
    ┌───────────────┐
    │ Send Welcome  │
    │     Email     │
    └───────┬───────┘
            │
            ▼
    ┌───────────────┐
    │  Auto Login   │
    │ Generate Token│
    │  Set Cookie   │
    └───────┬───────┘
            │
            ▼
    ┌───────────────┐
    │  Redirect to  │
    │   Home Page   │
    └───────────────┘
            │
            ▼
          END
```

### Key Steps:
1. User selects role (Donor or NGO)
2. Enters registration details
3. NGOs must upload 3 verification documents
4. OTP sent to email for verification
5. Account created with appropriate status
6. Welcome email sent and user auto-logged in

### Security Features:
- Email OTP verification (6-digit code)
- Password strength validation
- Document upload for NGOs
- Dual authentication (session + token)

---

## 3. NGO Verification Process

```mermaid
flowchart TD
    A[START] --> B[NGO Registers<br/>with Documents]
    B --> C[Status Set to<br/>Pending]
    C --> D[Admin Reviews<br/>Documents]
    D --> E[Calculate Score<br/>0-100 points]
    E --> F{Score >= 70?}
    F -->|Yes| G[Ready for Approval]
    F -->|No| H[Needs Attention]
    G --> I{Admin Decision}
    H --> I
    I -->|Approve| J[Status = Active]
    I -->|Reject| K[Status = Rejected]
    J --> L[Send Email<br/>Notification]
    K --> L
    L --> M[END]
```

### Credibility Scoring System:
- **Organization Name**: +15 points
- **Registration Number**: +25 points
- **Website URL**: +20 points
- **Phone Number**: +15 points
- **Documents (3+)**: +25 points
- **Total**: 100 points

### Score Categories:
- **70-100 points**: Ready for Approval (Green)
- **50-69 points**: Under Review (Yellow)
- **0-49 points**: Needs Attention (Red)

---

## 4. Donation Process Flow

```mermaid
flowchart TD
    A[START] --> B[Browse Active<br/>Campaigns]
    B --> C[Select Campaign<br/>View Details]
    C --> D[Enter Donation<br/>Amount]
    D --> E{Amount > Goal?}
    E -->|Yes| F[Show Warning<br/>Suggest Other Campaigns]
    E -->|No| G[Proceed to Payment]
    F --> H{User Confirms?}
    H -->|Yes| G
    H -->|No| I[Cancel]
    G --> J[Razorpay<br/>Payment Page]
    J --> K{Payment Success?}
    K -->|Yes| L[Update Campaign<br/>Amount]
    K -->|No| M[Show Error]
    L --> N[Generate Receipt]
    N --> O[Send Email<br/>Receipt]
    O --> P[Optional:<br/>Post to Social]
    P --> Q[END]
```

### Features:
1. **Overflow Protection**: Warns when donation exceeds remaining goal
2. **Alternative Suggestions**: Recommends other campaigns
3. **Secure Payment**: Razorpay integration
4. **Automated Receipts**: Tax-compliant receipts via email
5. **Social Sharing**: Optional donation activity sharing
6. **100% Pass-through**: No transaction fees

### Payment Gateway:
- **Provider**: Razorpay
- **Methods**: Credit/Debit Cards, UPI, Net Banking
- **Security**: PCI DSS compliant

---

## 5. Campaign Creation Flow

```mermaid
flowchart TD
    A[START] --> B[User Login]
    B --> C{Check User Role}
    C -->|Admin| D[Allow]
    C -->|NGO| E{Status = Active?}
    C -->|Donor| F[Access Denied]
    E -->|Yes| D
    E -->|No| G[Show Pending<br/>Message]
    D --> H[Fill Campaign Details<br/>Title, Description<br/>Goal Amount, Category]
    H --> I{Validate Data?}
    I -->|Yes| J[Create Campaign]
    I -->|No| K[Show Errors]
    J --> L[Set Status Active]
    L --> M[Display on<br/>Campaigns Page]
    M --> N[END]
```

### Access Control:
- **Admins**: Always allowed
- **Verified NGOs**: Status must be 'active'
- **Pending NGOs**: Shown verification pending message
- **Donors**: Access denied

### Required Fields:
- Campaign Title
- Description
- Goal Amount (minimum ₹1)
- Category (Education, Healthcare, Food, etc.)
- Location (optional)
- End Date (optional)

### Validation Rules:
- Title: 5-200 characters
- Description: 20-5000 characters
- Goal Amount: Positive number
- Category: From predefined list

---

## 6. Admin Dashboard Data Flow

```mermaid
flowchart TD
    A[START] --> B[Admin Logs In]
    B --> C[Access Dashboard]
    C --> D[Fetch Statistics]
    D --> E[Query Donations<br/>SUM amount<br/>WHERE completed]
    D --> F[Query Campaigns<br/>COUNT active]
    D --> G[Query Donors<br/>COUNT unique]
    E --> H[Calculate Stats<br/>Total Raised<br/>Active Campaigns<br/>Total Donors<br/>Receipts]
    F --> H
    G --> H
    H --> I[Display on<br/>Dashboard Cards]
    I --> J[Show Platform<br/>Status]
    J --> K[END]
```

### Dashboard Metrics:

#### 1. Total Raised
- **Source**: SUM of completed donations
- **Display**: Formatted (₹2.4L, ₹50K)
- **Update**: Real-time

#### 2. Active Campaigns
- **Source**: COUNT of campaigns with status='active'
- **Display**: Number
- **Update**: Real-time

#### 3. Total Donors
- **Source**: COUNT DISTINCT donor emails
- **Display**: Number
- **Update**: Real-time

#### 4. Receipts Generated
- **Source**: COUNT of receipt records
- **Display**: Number
- **Update**: Real-time

### Platform Status:
- Active campaigns running
- Total amount raised
- Number of unique donors
- Recent activity summary

---

## Database Optimization

### Techniques Used:
1. **Aggregation Functions**: SUM, COUNT for statistics
2. **Filtering**: WHERE clauses for completed donations
3. **Indexing**: On frequently queried fields
4. **Caching**: Document counts stored in profile

### Query Examples:

```sql
-- Total Raised
SELECT SUM(amount) FROM donations 
WHERE payment_status = 'completed';

-- Active Campaigns
SELECT COUNT(*) FROM campaigns 
WHERE status = 'active';

-- Unique Donors
SELECT COUNT(DISTINCT donor_email) FROM donations 
WHERE payment_status = 'completed';
```

---

## Security Features

### Authentication:
- **Session-based**: Django built-in sessions
- **Token-based**: MD5 hash tokens
- **Dual support**: Fallback mechanism

### Data Protection:
- **Password Hashing**: Django's PBKDF2
- **CSRF Protection**: For form submissions
- **CORS Configuration**: Controlled origins
- **SQL Injection**: ORM prevents attacks

### Email Security:
- **OTP Verification**: 6-digit codes
- **Expiry**: 10 minutes validity
- **One-time use**: Cannot reuse OTPs

---

## Technology Stack

### Frontend:
- **Framework**: React.js 18
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **Routing**: React Router v6

### Backend:
- **Framework**: Django 5.2.6
- **API**: Django REST Framework
- **Database**: SQLite
- **Authentication**: Django Auth + Custom Tokens

### External Services:
- **Payment**: Razorpay
- **Email**: Gmail SMTP
- **File Storage**: Local media folder

---

## System Requirements

### Minimum Requirements:
- **OS**: Windows 10/11, macOS, Linux
- **RAM**: 4GB
- **Storage**: 500MB
- **Browser**: Chrome 90+, Firefox 88+, Edge 90+
- **Internet**: Broadband connection

### Development Requirements:
- **Python**: 3.8+
- **Node.js**: 16+
- **npm**: 8+
- **Django**: 5.2+
- **React**: 18+

---

## Deployment Architecture

```
┌─────────────────────────────────────────┐
│         Production Environment          │
├─────────────────────────────────────────┤
│                                         │
│  ┌──────────────┐    ┌──────────────┐ │
│  │   Frontend   │    │   Backend    │ │
│  │   (Nginx)    │◄──►│   (Gunicorn) │ │
│  │   Port 80    │    │   Port 8000  │ │
│  └──────────────┘    └──────┬───────┘ │
│                              │         │
│                              ▼         │
│                      ┌──────────────┐ │
│                      │   Database   │ │
│                      │   (SQLite)   │ │
│                      └──────────────┘ │
│                                         │
└─────────────────────────────────────────┘
```

---

## Future Enhancements

### Planned Features:
1. **SMS Notifications**: OTP via SMS
2. **WhatsApp Integration**: Quick contact
3. **Analytics Dashboard**: Detailed reports
4. **Mobile App**: iOS and Android
5. **Multi-language**: Hindi, regional languages
6. **Bulk Operations**: Mass email, reports
7. **API Documentation**: Swagger/OpenAPI
8. **Advanced Search**: Filters, sorting

---

## Conclusion

DONAURA provides a comprehensive donation management system with:
- ✅ Secure NGO verification
- ✅ Transparent fund tracking
- ✅ Automated receipt generation
- ✅ Intelligent overflow management
- ✅ Real-time statistics
- ✅ 100% donation pass-through

The modular architecture ensures easy maintenance and scalability for future enhancements.

---

**Document Version**: 1.0  
**Last Updated**: October 30, 2025  
**Project**: DONAURA - Donation Management System  
**Developed By**: Student Project Team
