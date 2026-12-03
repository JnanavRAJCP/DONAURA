import { useState, useRef } from 'react';
import { 
  Camera, 
  Image as ImageIcon, 
  X, 
  MapPin, 
  Smile, 
  Hash,
  Users,
  ChevronLeft,
  ChevronRight
} from 'lucide-react';

export default function PostCreator({ onPost, canPostDonation, canPostCampaign }) {
  const [isOpen, setIsOpen] = useState(false);
  const [step, setStep] = useState('compose'); // compose, preview
  const [text, setText] = useState('');
  const [images, setImages] = useState([]);
  const [currentImageIndex, setCurrentImageIndex] = useState(0);
  const [location, setLocation] = useState('');
  const [tags, setTags] = useState([]);
  const [tagInput, setTagInput] = useState('');
  const fileInputRef = useRef(null);

  const handleImageUpload = (e) => {
    const files = Array.from(e.target.files);
    files.forEach(file => {
      const reader = new FileReader();
      reader.onload = (event) => {
        setImages(prev => [...prev, {
          id: Date.now() + Math.random(),
          url: event.target.result,
          file: file
        }]);
      };
      reader.readAsDataURL(file);
    });
  };

  const removeImage = (id) => {
    setImages(prev => prev.filter(img => img.id !== id));
    if (currentImageIndex >= images.length - 1 && currentImageIndex > 0) {
      setCurrentImageIndex(currentImageIndex - 1);
    }
  };

  const handleTagInputKeyDown = (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      const tag = tagInput.trim();
      if (tag && !tags.includes(tag)) {
        setTags(prev => [...prev, tag]);
        setTagInput('');
      }
    }
  };

  const removeTag = (tag) => {
    setTags(prev => prev.filter(t => t !== tag));
  };

  const handlePost = (type) => {
    if (!text.trim() && images.length === 0) return;
    
    const postData = {
      text,
      images: images.map(img => img.url),
      location,
      tags,
      type
    };

    onPost(postData);
    
    // Reset form
    setText('');
    setImages([]);
    setLocation('');
    setTags([]);
    setCurrentImageIndex(0);
    setStep('compose');
    setIsOpen(false);
  };

  const nextImage = () => {
    setCurrentImageIndex((prev) => (prev + 1) % images.length);
  };

  const prevImage = () => {
    setCurrentImageIndex((prev) => (prev - 1 + images.length) % images.length);
  };

  if (!isOpen) {
    return (
      <div className="card p-4">
        <button
          onClick={() => setIsOpen(true)}
          className="w-full p-4 text-left text-gray-500 hover:bg-gray-50 rounded-xl border-2 border-dashed border-gray-200 hover:border-primary-200 transition-colors"
        >
          <div className="flex items-center gap-3">
            <Camera className="text-primary" size={24} />
            <span>Share your story...</span>
          </div>
        </button>
      </div>
    );
  }

  return (
    <div className="card p-0 overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b">
        <button onClick={() => setIsOpen(false)} className="text-gray-500 hover:text-gray-700">
          <X size={24} />
        </button>
        <h3 className="font-semibold">
          {step === 'compose' ? 'Create Post' : 'Preview'}
        </h3>
        <div className="w-6" /> {/* Spacer */}
      </div>

      {step === 'compose' && (
        <div className="p-4 space-y-4">
          {/* Text Input */}
          <textarea
            className="w-full border-none resize-none text-lg placeholder-gray-400 focus:outline-none"
            placeholder={canPostDonation ? "Share your donation story..." : "Share a campaign update..."}
            value={text}
            onChange={(e) => setText(e.target.value)}
            rows={4}
          />

          {/* Image Upload/Preview */}
          <div className="space-y-3">
            {images.length > 0 && (
              <div className="relative">
                <img
                  src={images[currentImageIndex]?.url}
                  alt="Upload preview"
                  className="w-full max-h-80 object-cover rounded-xl"
                />
                
                {images.length > 1 && (
                  <>
                    <button
                      onClick={prevImage}
                      className="absolute left-2 top-1/2 transform -translate-y-1/2 bg-black/50 text-white p-2 rounded-full hover:bg-black/70"
                    >
                      <ChevronLeft size={20} />
                    </button>
                    <button
                      onClick={nextImage}
                      className="absolute right-2 top-1/2 transform -translate-y-1/2 bg-black/50 text-white p-2 rounded-full hover:bg-black/70"
                    >
                      <ChevronRight size={20} />
                    </button>
                    
                    {/* Image indicators */}
                    <div className="absolute bottom-2 left-1/2 transform -translate-x-1/2 flex gap-1">
                      {images.map((_, index) => (
                        <div
                          key={index}
                          className={`w-2 h-2 rounded-full ${
                            index === currentImageIndex ? 'bg-white' : 'bg-white/50'
                          }`}
                        />
                      ))}
                    </div>
                  </>
                )}

                <button
                  onClick={() => removeImage(images[currentImageIndex]?.id)}
                  className="absolute top-2 right-2 bg-black/50 text-white p-1 rounded-full hover:bg-black/70"
                >
                  <X size={16} />
                </button>
              </div>
            )}

            <div className="flex items-center gap-2">
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                multiple
                onChange={handleImageUpload}
                className="hidden"
              />
              <button
                onClick={() => fileInputRef.current?.click()}
                className="flex items-center gap-2 px-3 py-2 bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors"
              >
                <ImageIcon size={20} />
                <span className="text-sm">Add Photos</span>
              </button>
            </div>
          </div>

          {/* Tags */}
          <div className="space-y-2">
            <div className="flex items-center gap-2 text-sm text-gray-600">
              <Hash size={16} />
              <span>Add tags</span>
            </div>
            <input
              type="text"
              placeholder="Type and press Enter..."
              value={tagInput}
              onChange={(e) => setTagInput(e.target.value)}
              onKeyDown={handleTagInputKeyDown}
              className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-200"
            />
            {tags.length > 0 && (
              <div className="flex flex-wrap gap-2">
                {tags.map((tag, index) => (
                  <span
                    key={index}
                    className="inline-flex items-center gap-1 px-2 py-1 bg-primary-100 text-primary-800 rounded-full text-sm"
                  >
                    #{tag}
                    <button
                      onClick={() => removeTag(tag)}
                      className="hover:text-primary-600"
                    >
                      <X size={12} />
                    </button>
                  </span>
                ))}
              </div>
            )}
          </div>

          {/* Location */}
          <div className="space-y-2">
            <div className="flex items-center gap-2 text-sm text-gray-600">
              <MapPin size={16} />
              <span>Add location</span>
            </div>
            <input
              type="text"
              placeholder="Where was this?"
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-200"
            />
          </div>

          {/* Action Buttons */}
          <div className="flex gap-2 pt-4">
            {canPostDonation && (
              <button
                onClick={() => handlePost('donation')}
                className="btn-primary flex-1"
                disabled={!text.trim() && images.length === 0}
              >
                Share Donation
              </button>
            )}
            {canPostCampaign && (
              <button
                onClick={() => handlePost('campaign')}
                className="btn-outline flex-1"
                disabled={!text.trim() && images.length === 0}
              >
                Share Update
              </button>
            )}
          </div>
        </div>
      )}
    </div>
  );
}