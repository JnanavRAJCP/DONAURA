# Social Post Delete Feature

## Overview
Added the ability for users to delete their own social media posts from the feed.

## Features Added

### Backend (Django)
- **New API Endpoint**: `DELETE /api/social/<post_id>/delete/`
- **Authorization**: Users can only delete their own posts, admins can delete any post
- **Security**: Proper authentication and permission checks

### Frontend (React)
- **Delete Button**: Added to the three-dot menu (⋯) on each post
- **Confirmation Dialog**: Users must confirm before deletion
- **Real-time Update**: Posts are removed from the feed immediately after deletion
- **Error Handling**: Proper error messages for failed deletions

## How to Use

1. **Navigate to Social Feed**: Go to the Social page in the app
2. **Find Your Post**: Locate a post you want to delete
3. **Open Menu**: Click the three dots (⋯) button in the top-right of the post
4. **Delete**: Click the "Delete" option with the trash icon
5. **Confirm**: Confirm the deletion in the popup dialog
6. **Done**: The post will be removed from the feed immediately

## Security Features

- **Authentication Required**: Only logged-in users can delete posts
- **Authorization Check**: Users can only delete their own posts
- **Admin Override**: Admin users can delete any post
- **Confirmation**: Double confirmation prevents accidental deletions

## Technical Details

### API Endpoint
```
DELETE /api/social/<uuid:post_id>/delete/
```

**Response Success (200)**:
```json
{
  "success": true,
  "message": "Post deleted successfully"
}
```

**Response Error (403)**:
```json
{
  "success": false,
  "message": "Permission denied. You can only delete your own posts."
}
```

### Frontend Integration
- Added `onDeletePost` prop to `SocialFeed` component
- Integrated with existing post management in `Social.jsx`
- Uses fetch API with proper authentication headers
- Updates local state immediately for responsive UI

## Files Modified

### Backend
- `Backend/api/views.py` - Added `delete_social_post` function
- `Backend/api/urls.py` - Added delete endpoint route

### Frontend
- `src/components/SocialFeed.jsx` - Added delete button and functionality
- `src/pages/Social.jsx` - Added delete handler integration

## Testing
- Backend endpoint validates properly with Django checks
- Frontend components have no syntax errors
- Ready for user testing in the application