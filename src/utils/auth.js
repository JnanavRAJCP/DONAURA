// Simple authentication utilities

export const API_BASE_URL = 'http://localhost:8000/api';

// Make authenticated API requests
export const apiRequest = async (endpoint, options = {}) => {
  const url = `${API_BASE_URL}${endpoint}`;
  
  const defaultOptions = {
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
    },
  };

  const mergedOptions = {
    ...defaultOptions,
    ...options,
    headers: {
      ...defaultOptions.headers,
      ...options.headers,
    },
  };

  try {
    const response = await fetch(url, mergedOptions);
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    return await response.json();
  } catch (error) {
    console.error('API request failed:', error);
    throw error;
  }
};

// Check if user is authenticated
export const checkAuth = async () => {
  try {
    const data = await apiRequest('/auth/status/');
    return data.authenticated ? data.user : null;
  } catch (error) {
    console.error('Auth check failed:', error);
    return null;
  }
};

// Login user
export const loginUser = async (credentials) => {
  try {
    const data = await apiRequest('/auth/login/', {
      method: 'POST',
      body: JSON.stringify(credentials),
    });
    return data;
  } catch (error) {
    console.error('Login failed:', error);
    throw error;
  }
};

// Register user
export const registerUser = async (userData) => {
  try {
    const data = await apiRequest('/auth/register/', {
      method: 'POST',
      body: JSON.stringify(userData),
    });
    return data;
  } catch (error) {
    console.error('Registration failed:', error);
    throw error;
  }
};

// Logout user
export const logoutUser = async () => {
  try {
    await apiRequest('/auth/logout/', {
      method: 'POST',
    });
  } catch (error) {
    console.error('Logout failed:', error);
    throw error;
  }
};

// Legacy authAPI object for compatibility
export const authAPI = {
  checkAuth,
  loginUser,
  registerUser,
  logoutUser,
  apiRequest,
  
  // Get current user (synchronous - returns cached user or null)
  getCurrentUser: () => {
    // For now, return a simple user object or null
    // In a real app, this would check localStorage or context
    try {
      const userData = localStorage.getItem('user');
      return userData ? JSON.parse(userData) : null;
    } catch {
      return null;
    }
  },
  
  // Additional methods that might be expected
  getFAQs: async () => {
    try {
      return await apiRequest('/faqs/');
    } catch (error) {
      console.error('Get FAQs failed:', error);
      throw error;
    }
  },
  
  getCampaigns: async () => {
    try {
      return await apiRequest('/campaigns/');
    } catch (error) {
      console.error('Get campaigns failed:', error);
      throw error;
    }
  }
};