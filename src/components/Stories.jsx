import { useState, useEffect, useRef } from 'react';
import { 
  Plus, 
  X, 
  ChevronLeft, 
  ChevronRight, 
  Camera, 
  Type, 
  Pause, 
  Play,
  Volume2,
  VolumeX,
  Send,
  Heart,
  MoreHorizontal
} from 'lucide-react';

const STORY_DURATION = 7000; // 7 seconds per story

export default function Stories({ onAddStory }) {
  const [stories, setStories] = useState([]);
  const [currentStoryIndex, setCurrentStoryIndex] = useState(-1);
  const [currentSlideIndex, setCurrentSlideIndex] = useState(0);
  const [isPlaying, setIsPlaying] = useState(true);
  const [isMuted, setIsMuted] = useState(false);
  const [showCreateStory, setShowCreateStory] = useState(false);
  const [replyText, setReplyText] = useState('');
  const progressRef = useRef(null);
  const timerRef = useRef(null);
  const currentUser = typeof window !== 'undefined' ? localStorage.getItem('currentUserEmail') : 'Anonymous';

  useEffect(() => {
    // Load stories from localStorage
    const savedStories = localStorage.getItem('user_stories');
    if (savedStories) {
      const parsed = JSON.parse(savedStories);
      // Filter out expired stories (older than 24 hours)
      const now = Date.now();
      const validStories = parsed.filter(story => 
        now - story.timestamp < 24 * 60 * 60 * 1000
      );
      setStories(validStories);
      if (validStories.length !== parsed.length) {
        localStorage.setItem('user_stories', JSON.stringify(validStories));
      }
    }
  }, []);

  useEffect(() => {
    if (currentStoryIndex >= 0 && isPlaying) {
      startStoryTimer();
    } else {
      clearTimer();
    }
    return () => clearTimer();
  }, [currentStoryIndex, currentSlideIndex, isPlaying]);

  const clearTimer = () => {
    if (timerRef.current) {
      clearTimeout(timerRef.current);
      timerRef.current = null;
    }
  };

  const startStoryTimer = () => {
    clearTimer();
    timerRef.current = setTimeout(() => {
      nextSlide();
    }, STORY_DURATION);
  };

  const nextSlide = () => {
    const currentStory = stories[currentStoryIndex];
    if (!currentStory) return;

    if (currentSlideIndex < currentStory.slides.length - 1) {
      setCurrentSlideIndex(prev => prev + 1);
    } else {
      nextStory();
    }
  };

  const prevSlide = () => {
    if (currentSlideIndex > 0) {
      setCurrentSlideIndex(prev => prev - 1);
    } else {
      prevStory();
    }
  };

  const nextStory = () => {
    if (currentStoryIndex < stories.length - 1) {
      setCurrentStoryIndex(prev => prev + 1);
      setCurrentSlideIndex(0);
    } else {
      closeStoryViewer();
    }
  };

  const prevStory = () => {
    if (currentStoryIndex > 0) {
      setCurrentStoryIndex(prev => prev - 1);
      setCurrentSlideIndex(0);
    }
  };

  const openStoryViewer = (index) => {
    setCurrentStoryIndex(index);
    setCurrentSlideIndex(0);
    setIsPlaying(true);
  };

  const closeStoryViewer = () => {
    setCurrentStoryIndex(-1);
    setCurrentSlideIndex(0);
    setIsPlaying(false);
    clearTimer();
  };

  const addNewStory = (storyData) => {
    const newStory = {
      id: Date.now(),
      user: currentUser,
      timestamp: Date.now(),
      slides: [storyData]
    };

    const updatedStories = [newStory, ...stories];
    setStories(updatedStories);
    localStorage.setItem('user_stories', JSON.stringify(updatedStories));
    
    if (onAddStory) onAddStory(newStory);
    setShowCreateStory(false);
  };

  const sendReply = () => {
    if (!replyText.trim()) return;
    // In a real app, this would send a message to the story owner
    console.log('Reply sent:', replyText);
    setReplyText('');
  };

  const formatTimeAgo = (timestamp) => {
    const now = Date.now();
    const diff = now - timestamp;
    const hours = Math.floor(diff / (1000 * 60 * 60));
    
    if (hours < 1) return 'now';
    if (hours < 24) return `${hours}h`;
    return '1d';
  };

  // Story Creator Component
  const StoryCreator = ({ onClose, onCreate }) => {
    const [image, setImage] = useState('');
    const [text, setText] = useState('');
    const [backgroundColor, setBackgroundColor] = useState('#4f46e5');
    const fileInputRef = useRef(null);

    const handleImageUpload = (e) => {
      const file = e.target.files[0];
      if (file) {
        const reader = new FileReader();
        reader.onload = (event) => {
          setImage(event.target.result);
        };
        reader.readAsDataURL(file);
      }
    };

    const createStory = () => {
      if (!image && !text.trim()) return;
      
      onCreate({
        type: image ? 'image' : 'text',
        image,
        text,
        backgroundColor: image ? null : backgroundColor,
        timestamp: Date.now()
      });
    };

    return (
      <div className="fixed inset-0 bg-black z-50 flex items-center justify-center">
        <div className="w-full max-w-sm h-full bg-black text-white flex flex-col">
          {/* Header */}
          <div className="flex items-center justify-between p-4 bg-black/50">
            <button onClick={onClose} className="text-white">
              <X size={24} />
            </button>
            <h3 className="font-semibold">Create Story</h3>
            <button 
              onClick={createStory}
              disabled={!image && !text.trim()}
              className={`font-semibold ${
                (image || text.trim()) ? 'text-primary' : 'text-gray-500'
              }`}
            >
              Share
            </button>
          </div>

          {/* Content Area */}
          <div 
            className="flex-1 flex items-center justify-center relative"
            style={{ backgroundColor: !image ? backgroundColor : 'transparent' }}
          >
            {image ? (
              <img src={image} alt="Story" className="w-full h-full object-cover" />
            ) : (
              <div className="text-center p-8">
                <textarea
                  value={text}
                  onChange={(e) => setText(e.target.value)}
                  placeholder="Type something..."
                  className="w-full bg-transparent text-white text-xl text-center placeholder-white/70 resize-none focus:outline-none"
                  rows={4}
                />
              </div>
            )}
            
            {/* Text overlay for image stories */}
            {image && text && (
              <div className="absolute inset-x-0 bottom-20 text-center">
                <div className="bg-black/50 text-white px-4 py-2 rounded-lg mx-4">
                  {text}
                </div>
              </div>
            )}
          </div>

          {/* Controls */}
          <div className="p-4 bg-black/50 space-y-4">
            <input
              ref={fileInputRef}
              type="file"
              accept="image/*"
              onChange={handleImageUpload}
              className="hidden"
            />
            
            <div className="flex items-center gap-4">
              <button 
                onClick={() => fileInputRef.current?.click()}
                className="flex items-center gap-2 px-4 py-2 bg-white/20 rounded-lg"
              >
                <Camera size={20} />
                <span>Photo</span>
              </button>
              
              <button 
                onClick={() => setImage('')}
                className="flex items-center gap-2 px-4 py-2 bg-white/20 rounded-lg"
              >
                <Type size={20} />
                <span>Text</span>
              </button>
            </div>

            {!image && (
              <div className="flex gap-2">
                {['#4f46e5', '#ef4444', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899'].map((color) => (
                  <button
                    key={color}
                    onClick={() => setBackgroundColor(color)}
                    className={`w-8 h-8 rounded-full ${
                      backgroundColor === color ? 'ring-2 ring-white' : ''
                    }`}
                    style={{ backgroundColor: color }}
                  />
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    );
  };

  // Story Viewer Component
  const StoryViewer = () => {
    const currentStory = stories[currentStoryIndex];
    const currentSlide = currentStory?.slides[currentSlideIndex];
    
    if (!currentStory || !currentSlide) return null;

    return (
      <div className="fixed inset-0 bg-black z-50">
        {/* Progress bars */}
        <div className="absolute top-4 left-4 right-4 flex gap-1 z-10">
          {currentStory.slides.map((_, index) => (
            <div key={index} className="flex-1 h-0.5 bg-white/30 rounded">
              <div 
                className={`h-full bg-white rounded transition-all duration-100 ${
                  index < currentSlideIndex ? 'w-full' : 
                  index === currentSlideIndex ? 'w-0 animate-pulse' : 'w-0'
                }`}
                style={{
                  animation: index === currentSlideIndex && isPlaying 
                    ? `progress ${STORY_DURATION}ms linear` 
                    : 'none'
                }}
              />
            </div>
          ))}
        </div>

        {/* Header */}
        <div className="absolute top-6 left-4 right-4 flex items-center justify-between z-10 mt-6">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-gradient-to-r from-primary-400 to-primary-600 rounded-full flex items-center justify-center text-white text-sm font-semibold">
              {currentStory.user.charAt(0).toUpperCase()}
            </div>
            <div>
              <div className="text-white font-semibold text-sm">{currentStory.user}</div>
              <div className="text-white/70 text-xs">{formatTimeAgo(currentStory.timestamp)}</div>
            </div>
          </div>
          
          <div className="flex items-center gap-2">
            <button 
              onClick={() => setIsPlaying(!isPlaying)}
              className="text-white/70 hover:text-white"
            >
              {isPlaying ? <Pause size={20} /> : <Play size={20} />}
            </button>
            <button 
              onClick={() => setIsMuted(!isMuted)}
              className="text-white/70 hover:text-white"
            >
              {isMuted ? <VolumeX size={20} /> : <Volume2 size={20} />}
            </button>
            <button onClick={closeStoryViewer} className="text-white/70 hover:text-white">
              <X size={24} />
            </button>
          </div>
        </div>

        {/* Story Content */}
        <div className="w-full h-full flex items-center justify-center">
          {currentSlide.type === 'image' ? (
            <img 
              src={currentSlide.image} 
              alt="Story" 
              className="w-full h-full object-cover"
            />
          ) : (
            <div 
              className="w-full h-full flex items-center justify-center text-white text-2xl font-semibold text-center p-8"
              style={{ backgroundColor: currentSlide.backgroundColor }}
            >
              {currentSlide.text}
            </div>
          )}
        </div>

        {/* Navigation Areas */}
        <button 
          onClick={prevSlide}
          className="absolute left-0 top-0 w-1/3 h-full z-10"
        />
        <button 
          onClick={nextSlide}
          className="absolute right-0 top-0 w-1/3 h-full z-10"
        />

        {/* Reply Input */}
        <div className="absolute bottom-4 left-4 right-4 z-10">
          <div className="flex items-center gap-2">
            <div className="flex-1 flex items-center bg-black/50 border border-white/30 rounded-full">
              <input
                type="text"
                placeholder="Reply to story..."
                value={replyText}
                onChange={(e) => setReplyText(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && sendReply()}
                className="flex-1 px-4 py-2 bg-transparent text-white placeholder-white/70 focus:outline-none"
              />
              <button
                onClick={sendReply}
                disabled={!replyText.trim()}
                className={`p-2 mr-2 rounded-full ${
                  replyText.trim() 
                    ? 'text-white hover:bg-white/10' 
                    : 'text-white/30 cursor-not-allowed'
                }`}
              >
                <Send size={16} />
              </button>
            </div>
            <button className="text-white/70 hover:text-white">
              <Heart size={24} />
            </button>
          </div>
        </div>

        {/* Custom CSS for progress animation */}
        <style jsx>{`
          @keyframes progress {
            from { width: 0% }
            to { width: 100% }
          }
        `}</style>
      </div>
    );
  };

  return (
    <>
      {/* Stories Bar */}
      <div className="bg-white border-b border-gray-200 p-4 overflow-x-auto">
        <div className="flex gap-4">
          {/* Add Story Button */}
          <button
            onClick={() => setShowCreateStory(true)}
            className="flex-shrink-0 flex flex-col items-center gap-1"
          >
            <div className="w-16 h-16 border-2 border-dashed border-gray-300 rounded-full flex items-center justify-center hover:border-primary-300 transition-colors">
              <Plus size={24} className="text-gray-400" />
            </div>
            <span className="text-xs font-medium text-gray-600">Your Story</span>
          </button>

          {/* Story Rings */}
          {stories.map((story, index) => (
            <button
              key={story.id}
              onClick={() => openStoryViewer(index)}
              className="flex-shrink-0 flex flex-col items-center gap-1"
            >
              <div className="w-16 h-16 bg-gradient-to-r from-pink-500 to-orange-500 rounded-full p-0.5">
                <div className="w-full h-full bg-white rounded-full p-0.5">
                  <div className="w-full h-full bg-gradient-to-r from-primary-400 to-primary-600 rounded-full flex items-center justify-center text-white font-semibold text-lg">
                    {story.user.charAt(0).toUpperCase()}
                  </div>
                </div>
              </div>
              <span className="text-xs font-medium text-gray-600 max-w-16 truncate">
                {story.user === currentUser ? 'You' : story.user}
              </span>
            </button>
          ))}
        </div>
      </div>

      {/* Story Creator */}
      {showCreateStory && (
        <StoryCreator 
          onClose={() => setShowCreateStory(false)}
          onCreate={addNewStory}
        />
      )}

      {/* Story Viewer */}
      {currentStoryIndex >= 0 && <StoryViewer />}
    </>
  );
}