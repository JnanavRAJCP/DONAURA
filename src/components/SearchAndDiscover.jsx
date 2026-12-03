import { useState, useEffect } from 'react';
import { 
  Search, 
  Hash, 
  TrendingUp, 
  Users, 
  MapPin, 
  Clock, 
  Heart, 
  MessageCircle,
  X
} from 'lucide-react';

export default function SearchAndDiscover({ posts, onPostClick, isOpen, onClose }) {
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [trendingHashtags, setTrendingHashtags] = useState([]);
  const [recentSearches, setRecentSearches] = useState([]);
  const [searchType, setSearchType] = useState('all'); // all, users, hashtags, locations

  useEffect(() => {
    if (posts && posts.length > 0) {
      // Generate trending hashtags
      const hashtagCount = {};
      posts.forEach(post => {
        if (post.tags) {
          post.tags.forEach(tag => {
            hashtagCount[tag] = (hashtagCount[tag] || 0) + 1;
          });
        }
        // Also extract hashtags from text
        const textHashtags = (post.text || '').match(/#\w+/g) || [];
        textHashtags.forEach(tag => {
          const cleanTag = tag.substring(1);
          hashtagCount[cleanTag] = (hashtagCount[cleanTag] || 0) + 1;
        });
      });

      const trending = Object.entries(hashtagCount)
        .sort(([,a], [,b]) => b - a)
        .slice(0, 10)
        .map(([tag, count]) => ({ tag, count }));
      
      setTrendingHashtags(trending);
    }

    // Load recent searches
    const saved = localStorage.getItem('recent_searches');
    if (saved) {
      setRecentSearches(JSON.parse(saved));
    }
  }, [posts]);

  useEffect(() => {
    if (searchQuery.trim()) {
      performSearch(searchQuery);
    } else {
      setSearchResults([]);
    }
  }, [searchQuery, searchType, posts]);

  const performSearch = (query) => {
    if (!posts || posts.length === 0) return;

    const lowerQuery = query.toLowerCase();
    let results = [];

    if (searchType === 'all' || searchType === 'posts') {
      // Search in post content
      const postResults = posts.filter(post => {
        const text = (post.text || '').toLowerCase();
        const user = (post.user || '').toLowerCase();
        const location = (post.location || '').toLowerCase();
        const tags = (post.tags || []).join(' ').toLowerCase();
        
        return text.includes(lowerQuery) || 
               user.includes(lowerQuery) || 
               location.includes(lowerQuery) ||
               tags.includes(lowerQuery);
      }).map(post => ({ ...post, type: 'post' }));
      
      results.push(...postResults);
    }

    if (searchType === 'all' || searchType === 'users') {
      // Search users
      const uniqueUsers = [...new Set(posts.map(post => post.user))];
      const userResults = uniqueUsers
        .filter(user => user.toLowerCase().includes(lowerQuery))
        .map(user => ({
          id: user,
          user,
          type: 'user',
          postsCount: posts.filter(post => post.user === user).length,
          totalLikes: posts.filter(post => post.user === user).reduce((sum, post) => sum + (post.likes || 0), 0)
        }));
      
      results.push(...userResults);
    }

    if (searchType === 'all' || searchType === 'hashtags') {
      // Search hashtags
      const hashtagResults = trendingHashtags
        .filter(({ tag }) => tag.toLowerCase().includes(lowerQuery))
        .map(({ tag, count }) => ({
          id: tag,
          tag,
          type: 'hashtag',
          count,
          posts: posts.filter(post => 
            (post.tags && post.tags.includes(tag)) ||
            (post.text && post.text.includes(`#${tag}`))
          )
        }));
      
      results.push(...hashtagResults);
    }

    if (searchType === 'all' || searchType === 'locations') {
      // Search locations
      const uniqueLocations = [...new Set(posts.filter(post => post.location).map(post => post.location))];
      const locationResults = uniqueLocations
        .filter(location => location.toLowerCase().includes(lowerQuery))
        .map(location => ({
          id: location,
          location,
          type: 'location',
          postsCount: posts.filter(post => post.location === location).length
        }));
      
      results.push(...locationResults);
    }

    setSearchResults(results);
  };

  const addToRecentSearches = (query) => {
    const recent = recentSearches.filter(item => item !== query);
    const updated = [query, ...recent].slice(0, 5);
    setRecentSearches(updated);
    localStorage.setItem('recent_searches', JSON.stringify(updated));
  };

  const handleSearch = (query) => {
    if (query.trim()) {
      setSearchQuery(query);
      addToRecentSearches(query);
    }
  };

  const clearRecentSearches = () => {
    setRecentSearches([]);
    localStorage.removeItem('recent_searches');
  };

  const formatNumber = (num) => {
    if (num >= 1000000) return `${(num / 1000000).toFixed(1)}M`;
    if (num >= 1000) return `${(num / 1000).toFixed(1)}K`;
    return num.toString();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-white z-50 flex flex-col">
      {/* Header */}
      <div className="flex items-center gap-3 p-4 border-b">
        <button onClick={onClose} className="text-gray-500 hover:text-gray-700">
          <X size={24} />
        </button>
        <div className="flex-1 relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
          <input
            type="text"
            placeholder="Search posts, users, hashtags..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSearch(searchQuery)}
            className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-full focus:outline-none focus:ring-2 focus:ring-primary-200 focus:border-transparent"
            autoFocus
          />
        </div>
      </div>

      {/* Search Type Filter */}
      <div className="flex items-center gap-2 px-4 py-2 border-b bg-gray-50 overflow-x-auto">
        {[
          { key: 'all', label: 'All' },
          { key: 'posts', label: 'Posts' },
          { key: 'users', label: 'People' },
          { key: 'hashtags', label: 'Tags' },
          { key: 'locations', label: 'Places' }
        ].map(({ key, label }) => (
          <button
            key={key}
            onClick={() => setSearchType(key)}
            className={`px-4 py-2 rounded-full text-sm font-medium whitespace-nowrap ${
              searchType === key
                ? 'bg-primary text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto">
        {searchQuery.trim() ? (
          /* Search Results */
          <div className="divide-y">
            {searchResults.length === 0 ? (
              <div className="p-8 text-center text-gray-500">
                <Search size={48} className="mx-auto mb-4 opacity-50" />
                <p className="text-lg font-medium">No results found</p>
                <p>Try searching for something else</p>
              </div>
            ) : (
              searchResults.map((result, index) => (
                <div key={`${result.type}-${index}`} className="p-4 hover:bg-gray-50">
                  {result.type === 'post' && (
                    <div 
                      className="cursor-pointer"
                      onClick={() => {
                        onPostClick && onPostClick(result);
                        onClose();
                      }}
                    >
                      <div className="flex items-start gap-3">
                        <div className="w-10 h-10 bg-gradient-to-r from-primary-400 to-primary-600 rounded-full flex items-center justify-center text-white font-semibold">
                          {result.user.charAt(0).toUpperCase()}
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2 mb-1">
                            <span className="font-semibold">{result.user}</span>
                            <span className="text-xs text-gray-500">
                              {new Date(result.ts).toLocaleDateString()}
                            </span>
                          </div>
                          <p className="text-gray-700 text-sm line-clamp-2">{result.text}</p>
                          {result.location && (
                            <div className="flex items-center gap-1 mt-1 text-xs text-gray-500">
                              <MapPin size={12} />
                              <span>{result.location}</span>
                            </div>
                          )}
                          <div className="flex items-center gap-4 mt-2 text-xs text-gray-500">
                            <span className="flex items-center gap-1">
                              <Heart size={12} />
                              {result.likes || 0}
                            </span>
                            {result.tags && result.tags.length > 0 && (
                              <div className="flex gap-1">
                                {result.tags.slice(0, 3).map(tag => (
                                  <span key={tag} className="text-primary">#{tag}</span>
                                ))}
                              </div>
                            )}
                          </div>
                        </div>
                      </div>
                    </div>
                  )}

                  {result.type === 'user' && (
                    <div className="flex items-center gap-3">
                      <div className="w-12 h-12 bg-gradient-to-r from-primary-400 to-primary-600 rounded-full flex items-center justify-center text-white font-semibold text-lg">
                        {result.user.charAt(0).toUpperCase()}
                      </div>
                      <div className="flex-1">
                        <div className="font-semibold">{result.user}</div>
                        <div className="text-sm text-gray-500">
                          {result.postsCount} posts • {formatNumber(result.totalLikes)} total likes
                        </div>
                      </div>
                      <Users className="text-gray-400" size={20} />
                    </div>
                  )}

                  {result.type === 'hashtag' && (
                    <div 
                      className="flex items-center gap-3 cursor-pointer"
                      onClick={() => handleSearch(`#${result.tag}`)}
                    >
                      <div className="w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center">
                        <Hash className="text-gray-600" size={20} />
                      </div>
                      <div className="flex-1">
                        <div className="font-semibold">#{result.tag}</div>
                        <div className="text-sm text-gray-500">
                          {formatNumber(result.count)} posts
                        </div>
                      </div>
                      <TrendingUp className="text-gray-400" size={20} />
                    </div>
                  )}

                  {result.type === 'location' && (
                    <div 
                      className="flex items-center gap-3 cursor-pointer"
                      onClick={() => handleSearch(result.location)}
                    >
                      <div className="w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center">
                        <MapPin className="text-gray-600" size={20} />
                      </div>
                      <div className="flex-1">
                        <div className="font-semibold">{result.location}</div>
                        <div className="text-sm text-gray-500">
                          {result.postsCount} posts
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        ) : (
          /* Discover Content */
          <div className="space-y-6 p-4">
            {/* Recent Searches */}
            {recentSearches.length > 0 && (
              <div>
                <div className="flex items-center justify-between mb-3">
                  <h3 className="font-semibold text-gray-900">Recent</h3>
                  <button
                    onClick={clearRecentSearches}
                    className="text-sm text-primary hover:text-primary-600"
                  >
                    Clear all
                  </button>
                </div>
                <div className="space-y-2">
                  {recentSearches.map((query, index) => (
                    <button
                      key={index}
                      onClick={() => setSearchQuery(query)}
                      className="flex items-center gap-3 w-full text-left p-2 hover:bg-gray-50 rounded-lg"
                    >
                      <Clock className="text-gray-400" size={16} />
                      <span>{query}</span>
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Trending Hashtags */}
            {trendingHashtags.length > 0 && (
              <div>
                <h3 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
                  <TrendingUp size={18} />
                  Trending
                </h3>
                <div className="space-y-2">
                  {trendingHashtags.map(({ tag, count }) => (
                    <button
                      key={tag}
                      onClick={() => handleSearch(`#${tag}`)}
                      className="flex items-center justify-between w-full text-left p-3 hover:bg-gray-50 rounded-lg"
                    >
                      <div>
                        <div className="font-semibold text-gray-900">#{tag}</div>
                        <div className="text-sm text-gray-500">
                          {formatNumber(count)} posts
                        </div>
                      </div>
                      <Hash className="text-gray-400" size={16} />
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Quick Actions */}
            <div>
              <h3 className="font-semibold text-gray-900 mb-3">Explore</h3>
              <div className="grid grid-cols-2 gap-3">
                <button
                  onClick={() => {
                    setSearchType('users');
                    setSearchQuery('');
                  }}
                  className="p-4 bg-gradient-to-r from-blue-50 to-blue-100 rounded-xl text-left"
                >
                  <Users className="text-blue-600 mb-2" size={24} />
                  <div className="font-semibold text-blue-900">People</div>
                  <div className="text-sm text-blue-700">Find users</div>
                </button>
                <button
                  onClick={() => {
                    setSearchType('hashtags');
                    setSearchQuery('');
                  }}
                  className="p-4 bg-gradient-to-r from-green-50 to-green-100 rounded-xl text-left"
                >
                  <Hash className="text-green-600 mb-2" size={24} />
                  <div className="font-semibold text-green-900">Tags</div>
                  <div className="text-sm text-green-700">Browse topics</div>
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}