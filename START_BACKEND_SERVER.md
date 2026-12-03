# Start Backend Server

## Quick Start

Run this command in your terminal:

```bash
cd demo/DONAURA/Backend
python run_server.py
```

OR

```bash
cd demo/DONAURA/Backend
python manage.py runserver
```

## What's Ready

✅ **7 NGOs pending verification:**
1. testngo1761704437 (testngo1761704437@example.com)
2. ngotest1761709686 (ngotest1761709686@example.com)
3. test_ngo_3436 (test_ngo_4320@example.com)
4. test_ngo_2453 (test_ngo_2054@example.com)
5. test_ngo_32464 (test_ngo_32464@example.com)
6. test_ngo_28315 (test_ngo_28315@example.com)
7. test_ngo_63007 (test_ngo_63007@example.com)

✅ **Admin user ready:**
- Username: `admin`
- Password: `admin123`
- Email: admin@donaura.com

✅ **API Endpoints working:**
- GET `/api/admin/pending-ngos/` - Get pending NGOs
- GET `/api/admin/verification-stats/` - Get statistics
- POST `/api/admin/verify-ngo-simple/<user_id>/` - Approve/Reject NGO

## After Starting Server

1. **Login as Admin**
   - Go to http://localhost:5173/login
   - Username: `admin`
   - Password: `admin123`

2. **Navigate to Verify NGOs**
   - Click "Verify NGOs" in the navbar
   - You should see all 7 pending NGOs

3. **Verify NGOs**
   - Review each NGO's details
   - Click "Approve" or "Reject"

## Server Should Be Running On

- Backend: http://localhost:8000
- Frontend: http://localhost:5173

## Troubleshooting

If NGOs still don't show:
1. Make sure Backend server is running (not donaura_backend)
2. Check browser console for errors
3. Verify you're logged in as admin
4. Try refreshing the page
