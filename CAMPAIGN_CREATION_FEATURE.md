# Campaign Creation Feature

## Overview
This feature allows verified NGOs and Admins to create fundraising campaigns on the DONAURA platform.

## Access Control

### Who Can Create Campaigns?
1. **Admins** - Full access to create campaigns
2. **Verified NGOs** - NGOs with `status='active'` can create campaigns
3. **Pending NGOs** - Cannot create campaigns until verified by admin
4. **Regular Users (Donors)** - Cannot create campaigns

## Implementation Details

### Backend (Django)

#### Models (`api/models.py`)
- **UserProfile Model**
  - Added `can_create_campaigns` property
  - Checks if user is Admin or verified NGO (status='active')
  - Supports both 'NGO' and 'Benificiary' roles for backward compatibility

- **Campaign Model**
  - Uses `creator` field (ForeignKey to User)
  - Tracks campaign creator for permissions and dashboard stats

#### Views (`api/views.py`)
- **create_campaign endpoint** (`POST /api/campaigns/`)
  - Requires authentication (session or token)
  - Validates user role and status
  - Only allows Admins and verified NGOs to create campaigns
  - Returns appropriate error messages for unauthorized users

#### Permissions Logic
```python
# Admin - always allowed
if profile.role == 'Admin':
    allowed = True

# NGO - only if verified (status='active')
elif profile.role in ['NGO', 'Benificiary']:
    if profile.status == 'active':
        allowed = True
    else:
        return error: "Your NGO account must be verified"

# Regular users - not allowed
else:
    return error: "Only verified NGOs and Admins can create campaigns"
```

### Frontend (React)

#### New Page: `CreateCampaignPage.jsx`
- Full-page form for creating campaigns
- Fields:
  - Title (required)
  - Description (required)
  - Category (required) - dropdown with predefined options
  - Goal Amount (required) - in INR
  - Location (optional)
  - End Date (optional)
- Real-time character count for description
- Amount formatting with Indian locale
- Success/error message display
- Auto-redirect to campaigns page after successful creation

#### Campaigns Page (`Campaigns.jsx`)
- Added "+ Create Campaign" button in the page header
- Only visible to:
  - Admins (always)
  - NGOs with `status='active'`
- Shows pending verification message for NGOs awaiting approval
- Button navigates to `/create-campaign` page
- Uses `useAuth` hook for proper user context

#### Routing (`App.jsx`)
- New route: `/create-campaign`
- Protected with `RequireAuth` component
- Allowed roles: `["Admin", "NGO"]`
- Additional permission check in the page component

## User Experience

### For Admins
1. Navigate to Campaigns page
2. See "+ Create Campaign" button in the page header
3. Click to access campaign creation form
4. Fill in campaign details
5. Submit to create campaign immediately

### For Verified NGOs
1. Register as NGO with required documents
2. Wait for admin verification
3. Once verified (status='active'), navigate to Campaigns page
4. See "+ Create Campaign" button in the page header
5. Create campaigns for their organization

### For Pending NGOs
1. Register as NGO
2. Navigate to Campaigns page
3. See message: "⏳ Verification Pending: Your NGO account is awaiting admin approval"
4. No "+ Create Campaign" button visible
5. Wait for admin approval
6. Once approved, gain access to campaign creation

### For Regular Users (Donors)
1. Navigate to Campaigns page
2. No "+ Create Campaign" button visible
3. Can only view and donate to existing campaigns
4. If they try to access `/create-campaign` directly:
   - Redirected to home page
   - See "Access denied" message

## API Endpoints

### Create Campaign
```
POST /api/campaigns/
Content-Type: application/json
X-Auth-Token: <token> (or session cookie)

Request Body:
{
  "title": "Campaign Title",
  "description": "Detailed description...",
  "category": "education",
  "goal_amount": 100000,
  "location": "Mumbai, Maharashtra",
  "end_date": "2025-12-31"
}

Success Response (200):
{
  "success": true,
  "campaign": {
    "id": "uuid",
    "title": "Campaign Title",
    "description": "...",
    "goal_amount": 100000,
    "raised_amount": 0,
    "creator": user_id,
    "creator_name": "NGO Name",
    ...
  },
  "message": "Campaign created successfully"
}

Error Response (403):
{
  "success": false,
  "error": "Only verified NGOs and Admins can create campaigns"
}
```

## Testing

Run the test script to verify permissions:
```bash
cd demo/DONAURA/Backend
python test_campaign_creation.py
```

Expected output:
- ✅ Admin can create campaigns: True
- ✅ Verified NGO can create campaigns: True
- ✅ Pending NGO can create campaigns: False
- ✅ Regular user can create campaigns: False

## Categories Available
1. Education
2. Healthcare
3. Food & Nutrition
4. Environment
5. Disaster Relief
6. Sports
7. Other

## Future Enhancements
- Image upload for campaigns
- Draft campaigns (save without publishing)
- Campaign templates
- Bulk campaign creation
- Campaign analytics dashboard
- Campaign approval workflow (optional)
