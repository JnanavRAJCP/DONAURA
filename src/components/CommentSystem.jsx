import { useState, useRef, useEffect } from 'react';
import { Heart, MessageCircle, Send, MoreHorizontal, X } from 'lucide-react';

export default function CommentSystem({ postId, comments, onAddComment, onLikeComment, isOpen, onClose }) {
  const [newComment, setNewComment] = useState('');
  const [replyingTo, setReplyingTo] = useState(null);
  const [replyText, setReplyText] = useState('');
  const commentInputRef = useRef(null);
  const currentUser = typeof window !== 'undefined' ? localStorage.getItem('currentUserEmail') : 'Anonymous';

  useEffect(() => {
    if (isOpen && commentInputRef.current) {
      commentInputRef.current.focus();
    }
  }, [isOpen]);

  const handleAddComment = () => {
    if (!newComment.trim()) return;
    
    const comment = {
      id: Date.now(),
      postId,
      user: currentUser,
      text: newComment,
      likes: 0,
      timestamp: Date.now(),
      replies: []
    };

    onAddComment(comment);
    setNewComment('');
  };

  const handleAddReply = (parentId) => {
    if (!replyText.trim()) return;
    
    const reply = {
      id: Date.now(),
      postId,
      parentId,
      user: currentUser,
      text: replyText,
      likes: 0,
      timestamp: Date.now()
    };

    onAddComment(reply);
    setReplyText('');
    setReplyingTo(null);
  };

  const formatTimeAgo = (timestamp) => {
    const now = Date.now();
    const diff = now - timestamp;
    const minutes = Math.floor(diff / (1000 * 60));
    const hours = Math.floor(diff / (1000 * 60 * 60));
    const days = Math.floor(diff / (1000 * 60 * 60 * 24));

    if (minutes < 1) return 'now';
    if (minutes < 60) return `${minutes}m`;
    if (hours < 24) return `${hours}h`;
    return `${days}d`;
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black/50 flex items-end justify-center z-50 md:items-center">
      <div className="bg-white w-full max-w-lg max-h-[80vh] flex flex-col rounded-t-2xl md:rounded-2xl">
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b">
          <h3 className="font-semibold">Comments</h3>
          <button onClick={onClose} className="text-gray-500 hover:text-gray-700">
            <X size={24} />
          </button>
        </div>

        {/* Comments List */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {comments.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              <MessageCircle size={48} className="mx-auto mb-2 opacity-50" />
              <p>No comments yet</p>
              <p className="text-sm">Be the first to comment!</p>
            </div>
          ) : (
            comments.map((comment) => (
              <div key={comment.id} className="space-y-2">
                <div className="flex gap-3">
                  <div className="w-8 h-8 bg-gradient-to-r from-primary-400 to-primary-600 rounded-full flex items-center justify-center text-white text-sm font-semibold">
                    {comment.user.charAt(0).toUpperCase()}
                  </div>
                  <div className="flex-1 space-y-1">
                    <div className="bg-gray-50 rounded-2xl px-3 py-2">
                      <div className="flex items-center gap-2 mb-1">
                        <span className="font-semibold text-sm">{comment.user}</span>
                        <span className="text-xs text-gray-500">{formatTimeAgo(comment.timestamp)}</span>
                      </div>
                      <p className="text-sm">{comment.text}</p>
                    </div>
                    
                    <div className="flex items-center gap-4 text-xs text-gray-500">
                      <button
                        onClick={() => onLikeComment(comment.id)}
                        className="flex items-center gap-1 hover:text-red-500"
                      >
                        <Heart size={12} className={comment.liked ? 'fill-red-500 text-red-500' : ''} />
                        {comment.likes > 0 && comment.likes}
                      </button>
                      <button
                        onClick={() => setReplyingTo(comment.id)}
                        className="hover:text-primary"
                      >
                        Reply
                      </button>
                    </div>

                    {/* Reply Input */}
                    {replyingTo === comment.id && (
                      <div className="flex gap-2 mt-2">
                        <input
                          type="text"
                          placeholder={`Reply to ${comment.user}...`}
                          value={replyText}
                          onChange={(e) => setReplyText(e.target.value)}
                          onKeyDown={(e) => e.key === 'Enter' && handleAddReply(comment.id)}
                          className="flex-1 px-3 py-1 text-sm border rounded-full focus:outline-none focus:ring-2 focus:ring-primary-200"
                        />
                        <button
                          onClick={() => handleAddReply(comment.id)}
                          className="text-primary hover:text-primary-600"
                        >
                          <Send size={16} />
                        </button>
                        <button
                          onClick={() => setReplyingTo(null)}
                          className="text-gray-500 hover:text-gray-700"
                        >
                          <X size={16} />
                        </button>
                      </div>
                    )}

                    {/* Replies */}
                    {comment.replies && comment.replies.length > 0 && (
                      <div className="ml-4 space-y-2 border-l-2 border-gray-100 pl-4">
                        {comment.replies.map((reply) => (
                          <div key={reply.id} className="flex gap-2">
                            <div className="w-6 h-6 bg-gradient-to-r from-gray-400 to-gray-600 rounded-full flex items-center justify-center text-white text-xs font-semibold">
                              {reply.user.charAt(0).toUpperCase()}
                            </div>
                            <div className="flex-1">
                              <div className="bg-gray-50 rounded-xl px-2 py-1">
                                <div className="flex items-center gap-2 mb-1">
                                  <span className="font-semibold text-xs">{reply.user}</span>
                                  <span className="text-xs text-gray-500">{formatTimeAgo(reply.timestamp)}</span>
                                </div>
                                <p className="text-xs">{reply.text}</p>
                              </div>
                              <button
                                onClick={() => onLikeComment(reply.id)}
                                className="flex items-center gap-1 text-xs text-gray-500 hover:text-red-500 mt-1"
                              >
                                <Heart size={10} className={reply.liked ? 'fill-red-500 text-red-500' : ''} />
                                {reply.likes > 0 && reply.likes}
                              </button>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))
          )}
        </div>

        {/* Comment Input */}
        <div className="border-t p-4">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-gradient-to-r from-primary-400 to-primary-600 rounded-full flex items-center justify-center text-white text-sm font-semibold">
              {currentUser.charAt(0).toUpperCase()}
            </div>
            <div className="flex-1 flex items-center bg-gray-50 rounded-full">
              <input
                ref={commentInputRef}
                type="text"
                placeholder="Add a comment..."
                value={newComment}
                onChange={(e) => setNewComment(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleAddComment()}
                className="flex-1 px-4 py-2 bg-transparent focus:outline-none"
              />
              <button
                onClick={handleAddComment}
                disabled={!newComment.trim()}
                className={`p-2 mr-2 rounded-full ${
                  newComment.trim() 
                    ? 'text-primary hover:bg-primary-50' 
                    : 'text-gray-300 cursor-not-allowed'
                }`}
              >
                <Send size={16} />
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}