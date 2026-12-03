# Quick Start: Campaign Creation Feature

## What Was Added?

### ✅ Backend Changes
1. **Permission System** - Only verified NGOs and Admins can create campaigns
2. **API Endpoint** - `POST /api/campaigns/` with proper authentication
3. **Model Updates** - Added `can_create_campaigns` property to UserProfile
4. **Role Support** - Supports both 'NGO' and 'Benificiary' roles

### ✅ Frontend Changes
1. **New Page** - `/create-campaign` with full campaign creation form
2. **Campaigns Page Button** - "+ Create Campaign" button in page header, visible only to authorized users
3. **Protected Route** - Role-based access control
4. **User Feedback** - Clear error messages for unauthorized access
5. **Pending NGO Notice** - Shows verification status message for pending NGOs

## How to Use

### As an Admin:
1. Login to your admin account
2. Navigate to the Campaigns page
3. Click "+ Create Campaign" button in the page header
4. Fill in the campaign details
5. Submit to create the campaign

### As an NGO:
1. Register as an NGO with required documents
2. Wait for admin verification
3. Once verified, navigate to the Campaigns page
4. You'll see "+ Create Campaign" button in the page header
5. Create campaigns for your organization

### As a Regular User:
- You cannot create campaigns
- You can only donate to existing campaigns

## Testing the Feature

### 1. Start the Backend Server
```bash
cd demo/DONAURA/Backend
python manage.py runserver
```

### 2. Start the Frontend Server
```bash
cd demo/DONAURA
npm run dev
```

### 3. Test Scenarios

#### Test 1: Admin Creates Campaign
- Login as admin
- Navigate to `/create-campaign`
- Fill form and submit
- ✅ Should succeed

#### Test 2: Verified NGO Creates Campaign
- Login as verified NGO (status='active')
- Navigate to `/create-campaign`
- Fill form and submit
- ✅ Should succeed

#### Test 3: Pending NGO Tries to Create Campaign
- Login as pending NGO (status='pending')
- Try to access `/create-campaign`
- ❌ Should see: "Your NGO account must be verified"

#### Test 4: Regular User Tries to Create Campaign
- Login as regular user
- Try to access `/create-campaign`
- ❌ Should be redirected to home page

## Files Modified

### Backend
- `demo/DONAURA/Backend/api/models.py` - Updated UserProfile permissions
- `demo/DONAURA/Backend/api/views.py` - Fixed create_campaign endpoint

### Frontend
- `demo/DONAURA/src/pages/CreateCampaignPage.jsx` - NEW: Campaign creation page
- `demo/DONAURA/src/pages/Campaigns.jsx` - Added "+ Create Campaign" button in page header
- `demo/DONAURA/src/App.jsx` - Added route for `/create-campaign`

## Key Features

### Form Validation
- All required fields validated
- Minimum goal amount: ₹1
- End date must be in the future
- Real-time character count for description

### User Experience
- Clear success/error messages
- Auto-redirect after successful creation
- Cancel button to go back
- Loading state during submission

### Security
- Authentication required (session or token)
- Role-based access control
- Status verification for NGOs
- CSRF protection disabled for development

## Troubleshooting

### "Authentication required" error
- Make sure you're logged in
- Check if auth token is stored in cookies/localStorage

### "Only verified NGOs and Admins can create campaigns" error
- Check your user role in the navbar
- If you're an NGO, verify your status is 'active'
- Contact admin for verification

### Campaign not appearing after creation
- Check browser console for errors
- Verify backend server is running
- Check if campaign was created in database

## Next Steps

1. ✅ Feature is ready to use
2. Test with different user roles
3. Create sample campaigns
4. Monitor for any issues
5. Consider adding image upload feature (future enhancement)
