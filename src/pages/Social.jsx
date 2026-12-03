import { useEffect, useState } from "react";
import { Search } from "lucide-react";
import SocialFeed from "../components/SocialFeed";
import PostCreator from "../components/PostCreator";
import SearchAndDiscover from "../components/SearchAndDiscover";
import Stories from "../components/Stories";

export default function Social() {
  const role = typeof window !== 'undefined' ? localStorage.getItem('role') : null;
  const email = typeof window !== 'undefined' ? localStorage.getItem('currentUserEmail') : null;

  const [posts, setPosts] = useState([]);
  const [showSearch, setShowSearch] = useState(false);

  useEffect(() => {
    // Load posts from localStorage if any exist
    const saved = typeof window !== 'undefined' ? localStorage.getItem('social_posts') : null;
    if (saved) {
      try {
        const savedPosts = JSON.parse(saved);
        setPosts(savedPosts);
      } catch (error) {
        console.error('Error loading saved posts:', error);
        setPosts([]);
      }
    }
  }, []);


  const canPostDonation = role === 'User';
  const canPostCampaign = role === 'Benificiary';
  


  const addPost = (postData) => {
    const newPost = {
      id: Date.now(),
      user: email || 'Anonymous',
      type: postData.type,
      text: postData.text,
      images: postData.images,
      location: postData.location,
      tags: postData.tags,
      likes: 0,
      ts: Date.now()
    };
    const next = [newPost, ...posts];
    setPosts(next);
    if (typeof window !== 'undefined') {
      localStorage.setItem('social_posts', JSON.stringify(next));
    }
  };

  const onLike = (id) => {
    const next = posts.map(p => p.id === id ? { ...p, likes: p.likes + 1 } : p);
    setPosts(next);
    if (typeof window !== 'undefined') {
      localStorage.setItem('social_posts', JSON.stringify(next));
    }
  };

  const clearAllPosts = () => {
    if (confirm('Are you sure you want to clear all posts from the social feed?')) {
      setPosts([]);
      // Clear from localStorage
      if (typeof window !== 'undefined') {
        localStorage.removeItem('social_posts');
        localStorage.removeItem('saved_posts');
        localStorage.removeItem('post_comments');
      }
      alert('✅ All posts cleared successfully!');
    }
  };

  const onDeletePost = (postId) => {
    const next = posts.filter(p => p.id !== postId);
    setPosts(next);
    if (typeof window !== 'undefined') {
      localStorage.setItem('social_posts', JSON.stringify(next));
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Stories Section */}
      <Stories onAddStory={(story) => console.log('New story:', story)} />
      
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Community Feed</h1>
          <p className="text-gray-600">See the latest donations and campaign updates</p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => setShowSearch(true)}
            className="bg-primary hover:bg-primary-600 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors flex items-center gap-2"
          >
            <Search size={16} />
            Search & Discover
          </button>
          {posts.length > 0 && (
            <button
              onClick={clearAllPosts}
              className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors"
            >
              🗑️ Clear All Posts
            </button>
          )}
        </div>
      </div>

      {/* Post Creator */}
      {(canPostDonation || canPostCampaign) && (
        <div className="card p-6">
          <PostCreator 
            onPost={addPost}
            canPostDonation={canPostDonation}
            canPostCampaign={canPostCampaign}
          />
        </div>
      )}

      {/* Social Feed */}
      <SocialFeed 
        posts={posts} 
        onLike={onLike}
        onSavePost={(postId, saved) => console.log('Post saved:', postId, saved)}
        onComment={(comment) => console.log('New comment:', comment)}
        onDeletePost={onDeletePost}
      />

      {/* Search and Discover */}
      <SearchAndDiscover
        posts={posts}
        onPostClick={(post) => console.log('Post clicked:', post)}
        isOpen={showSearch}
        onClose={() => setShowSearch(false)}
      />
    </div>
  );
}


