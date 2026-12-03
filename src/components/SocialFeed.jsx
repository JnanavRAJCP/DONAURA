import { useState, useEffect } from "react";
import { 
  MessageCircle, 
  Heart, 
  Megaphone, 
  Bookmark,
  BookmarkCheck,
  Share,
  MoreHorizontal,
  MapPin,
  ChevronLeft,
  ChevronRight,
  Trash2
} from "lucide-react";
import CommentSystem from './CommentSystem';

export default function SocialFeed({ posts: externalPosts, onLike, onSavePost, onComment, onDeletePost }) {
  const [posts, setPosts] = useState(externalPosts || []);
  const [savedPosts, setSavedPosts] = useState(new Set());
  const [comments, setComments] = useState({});
  const [activeComment, setActiveComment] = useState(null);
  const [imageIndexes, setImageIndexes] = useState({});
  const [doubleTapTimeout, setDoubleTapTimeout] = useState(null);
  const [activeDropdown, setActiveDropdown] = useState(null);

  useEffect(() => {
    if (externalPosts) setPosts(externalPosts);
    // Load saved posts from localStorage
    const saved = localStorage.getItem('saved_posts');
    if (saved) {
      setSavedPosts(new Set(JSON.parse(saved)));
    }
    // Load comments from localStorage
    const savedComments = localStorage.getItem('post_comments');
    if (savedComments) {
      setComments(JSON.parse(savedComments));
    }
  }, [externalPosts]);

  const like = (id) => {
    if (onLike) {
      onLike(id);
    } else {
      setPosts(posts.map(p => p.id === id ? { ...p, likes: p.likes + 1, liked: true } : p));
    }
  };

  const handleDoubleTapLike = (id) => {
    like(id);
  };

  const handleSingleTap = (id, callback) => {
    if (doubleTapTimeout) {
      clearTimeout(doubleTapTimeout);
      setDoubleTapTimeout(null);
      handleDoubleTapLike(id);
    } else {
      setDoubleTapTimeout(setTimeout(() => {
        setDoubleTapTimeout(null);
        if (callback) callback();
      }, 300));
    }
  };

  const toggleSave = (id) => {
    const newSavedPosts = new Set(savedPosts);
    if (savedPosts.has(id)) {
      newSavedPosts.delete(id);
    } else {
      newSavedPosts.add(id);
    }
    setSavedPosts(newSavedPosts);
    localStorage.setItem('saved_posts', JSON.stringify([...newSavedPosts]));
    if (onSavePost) onSavePost(id, !savedPosts.has(id));
  };

  const handleAddComment = (comment) => {
    const postComments = comments[comment.postId] || [];
    const updatedComments = {
      ...comments,
      [comment.postId]: [...postComments, comment]
    };
    setComments(updatedComments);
    localStorage.setItem('post_comments', JSON.stringify(updatedComments));
    if (onComment) onComment(comment);
  };

  const handleLikeComment = (commentId) => {
    const updatedComments = { ...comments };
    Object.keys(updatedComments).forEach(postId => {
      updatedComments[postId] = updatedComments[postId].map(comment => 
        comment.id === commentId 
          ? { ...comment, likes: comment.likes + 1, liked: true }
          : comment
      );
    });
    setComments(updatedComments);
    localStorage.setItem('post_comments', JSON.stringify(updatedComments));
  };

  const nextImage = (postId) => {
    const post = posts.find(p => p.id === postId);
    if (post && post.images && post.images.length > 1) {
      const currentIndex = imageIndexes[postId] || 0;
      const nextIndex = (currentIndex + 1) % post.images.length;
      setImageIndexes(prev => ({ ...prev, [postId]: nextIndex }));
    }
  };

  const prevImage = (postId) => {
    const post = posts.find(p => p.id === postId);
    if (post && post.images && post.images.length > 1) {
      const currentIndex = imageIndexes[postId] || 0;
      const prevIndex = (currentIndex - 1 + post.images.length) % post.images.length;
      setImageIndexes(prev => ({ ...prev, [postId]: prevIndex }));
    }
  };

  const formatTimeAgo = (timestamp) => {
    const now = Date.now();
    const diff = now - timestamp;
    const minutes = Math.floor(diff / (1000 * 60));
    const hours = Math.floor(diff / (1000 * 60 * 60));
    const days = Math.floor(diff / (1000 * 60 * 60 * 24));

    if (minutes < 1) return 'now';
    if (minutes < 60) return `${minutes}m ago`;
    if (hours < 24) return `${hours}h ago`;
    return `${days}d ago`;
  };

  const deletePost = async (postId) => {
    if (!window.confirm('Are you sure you want to delete this post?')) {
      return;
    }

    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`http://localhost:8000/api/social/${postId}/delete/`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        credentials: 'include',
      });

      const data = await response.json();

      if (data.success) {
        // Remove post from local state
        setPosts(posts.filter(p => p.id !== postId));
        setActiveDropdown(null);
        if (onDeletePost) onDeletePost(postId);
      } else {
        alert(data.message || 'Failed to delete post');
      }
    } catch (error) {
      console.error('Error deleting post:', error);
      alert('Failed to delete post. Please try again.');
    }
  };

  const toggleDropdown = (postId) => {
    setActiveDropdown(activeDropdown === postId ? null : postId);
  };

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = () => {
      setActiveDropdown(null);
    };
    
    if (activeDropdown) {
      document.addEventListener('click', handleClickOutside);
      return () => document.removeEventListener('click', handleClickOutside);
    }
  }, [activeDropdown]);

  return (
    <div className="w-full max-w-lg mx-auto space-y-0">
      {posts.length === 0 ? (
        <div className="bg-white border border-gray-200 rounded-lg p-8 text-center">
          <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <Megaphone size={32} className="text-gray-400" />
          </div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">No posts yet</h3>
          <p className="text-gray-500 mb-4">
            Be the first to share something with the community! Create a post to get started.
          </p>
        </div>
      ) : (
        posts.map((post) => {
        const currentImageIndex = imageIndexes[post.id] || 0;
        const postComments = comments[post.id] || [];
        const imagesToShow = post.images || (post.image ? [post.image] : []);
        
        return (
          <article key={post.id} className="bg-white border-b border-gray-200 last:border-b-0">
            {/* Post Header */}
            <div className="flex items-center justify-between p-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 bg-gradient-to-r from-primary-400 to-primary-600 rounded-full flex items-center justify-center text-white font-semibold">
                  {post.is_anonymous ? '?' : (post.user || post.author_name || 'U').charAt(0).toUpperCase()}
                </div>
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <p className="font-semibold text-sm">
                      {post.is_anonymous ? 'Anonymous Donor' : (post.user || post.author_name || 'Unknown User')}
                    </p>
                    <span className="text-xs px-2 py-0.5 rounded-full bg-primary-50 text-primary font-medium">
                      {post.type === "donation" ? "Donated" : "Campaign"}
                    </span>
                  </div>
                  {post.location && (
                    <div className="flex items-center gap-1 text-xs text-gray-500 mt-0.5">
                      <MapPin size={10} />
                      <span>{post.location}</span>
                    </div>
                  )}
                </div>
              </div>
              <div className="relative">
                <button 
                  onClick={(e) => {
                    e.stopPropagation();
                    toggleDropdown(post.id);
                  }}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <MoreHorizontal size={20} />
                </button>
                
                {/* Dropdown Menu */}
                {activeDropdown === post.id && (
                  <div className="absolute right-0 top-8 bg-white border border-gray-200 rounded-lg shadow-lg py-1 z-10 min-w-[120px]">
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        deletePost(post.id);
                      }}
                      className="w-full px-4 py-2 text-left text-sm text-red-600 hover:bg-red-50 flex items-center gap-2"
                    >
                      <Trash2 size={16} />
                      Delete
                    </button>
                  </div>
                )}
              </div>
            </div>

            {/* Post Images */}
            {imagesToShow.length > 0 && (
              <div className="relative aspect-square bg-gray-100">
                <img
                  src={imagesToShow[currentImageIndex]}
                  alt="Post content"
                  className="w-full h-full object-cover cursor-pointer"
                  onClick={() => handleSingleTap(post.id)}
                />
                
                {imagesToShow.length > 1 && (
                  <>
                    <button
                      onClick={() => prevImage(post.id)}
                      className="absolute left-2 top-1/2 transform -translate-y-1/2 bg-black/30 hover:bg-black/50 text-white p-2 rounded-full transition-colors"
                    >
                      <ChevronLeft size={16} />
                    </button>
                    <button
                      onClick={() => nextImage(post.id)}
                      className="absolute right-2 top-1/2 transform -translate-y-1/2 bg-black/30 hover:bg-black/50 text-white p-2 rounded-full transition-colors"
                    >
                      <ChevronRight size={16} />
                    </button>
                    
                    {/* Image Indicators */}
                    <div className="absolute bottom-3 left-1/2 transform -translate-x-1/2 flex gap-1">
                      {imagesToShow.map((_, index) => (
                        <div
                          key={index}
                          className={`w-2 h-2 rounded-full ${
                            index === currentImageIndex 
                              ? 'bg-white' 
                              : 'bg-white/50'
                          }`}
                        />
                      ))}
                    </div>
                  </>
                )}
              </div>
            )}

            {/* Post Actions */}
            <div className="px-4 py-3">
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-4">
                  <button 
                    onClick={() => like(post.id)}
                    className={`transition-colors ${
                      post.liked 
                        ? 'text-red-500 hover:text-red-600' 
                        : 'text-gray-700 hover:text-gray-900'
                    }`}
                  >
                    <Heart 
                      size={24} 
                      className={post.liked ? 'fill-current' : ''} 
                    />
                  </button>
                  <button 
                    onClick={() => setActiveComment(post.id)}
                    className="text-gray-700 hover:text-gray-900 transition-colors"
                  >
                    <MessageCircle size={24} />
                  </button>
                  <button className="text-gray-700 hover:text-gray-900 transition-colors">
                    <Share size={24} />
                  </button>
                </div>
                <button 
                  onClick={() => toggleSave(post.id)}
                  className="text-gray-700 hover:text-gray-900 transition-colors"
                >
                  {savedPosts.has(post.id) ? (
                    <BookmarkCheck size={24} className="text-primary" />
                  ) : (
                    <Bookmark size={24} />
                  )}
                </button>
              </div>

              {/* Likes Count */}
              {post.likes > 0 && (
                <div className="font-semibold text-sm mb-2">
                  {post.likes} {post.likes === 1 ? 'like' : 'likes'}
                </div>
              )}

              {/* Post Caption */}
              <div className="text-sm space-y-1">
                <div>
                  <span className="font-semibold mr-2">{post.user}</span>
                  <span>{post.text}</span>
                </div>
                
                {/* Tags */}
                {post.tags && post.tags.length > 0 && (
                  <div className="flex flex-wrap gap-1">
                    {post.tags.map((tag, index) => (
                      <span key={index} className="text-primary hover:underline cursor-pointer">
                        #{tag}
                      </span>
                    ))}
                  </div>
                )}
              </div>

              {/* Comments Preview */}
              {postComments.length > 0 && (
                <button 
                  onClick={() => setActiveComment(post.id)}
                  className="text-sm text-gray-500 hover:text-gray-700 mt-2 block"
                >
                  View all {postComments.length} {postComments.length === 1 ? 'comment' : 'comments'}
                </button>
              )}

              {/* Timestamp */}
              <div className="text-xs text-gray-500 mt-2 uppercase tracking-wider">
                {formatTimeAgo(post.ts || Date.now())}
              </div>
            </div>
          </article>
        );
        })
      )}
      
      {/* Comment System */}
      <CommentSystem 
        postId={activeComment}
        comments={comments[activeComment] || []}
        onAddComment={handleAddComment}
        onLikeComment={handleLikeComment}
        isOpen={activeComment !== null}
        onClose={() => setActiveComment(null)}
      />
    </div>
  );
}
