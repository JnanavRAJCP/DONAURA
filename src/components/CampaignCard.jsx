import { motion } from "framer-motion";
import { MoreHorizontal, Trash2, Edit } from "lucide-react";
import { useState, useEffect, useRef } from "react";
import { Link } from "react-router-dom";

export default function CampaignCard({ campaign, onDelete, showActions = false }) {
  const [showDropdown, setShowDropdown] = useState(false);
  const dropdownRef = useRef(null);

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setShowDropdown(false);
      }
    };

    if (showDropdown) {
      document.addEventListener('mousedown', handleClickOutside);
      return () => document.removeEventListener('mousedown', handleClickOutside);
    }
  }, [showDropdown]);
  // Handle both old format (raised/goal) and new API format (raised_amount/goal_amount)
  const raised = campaign.raised_amount || campaign.raised || 0;
  
  const handleDelete = async () => {
    if (!window.confirm(`Are you sure you want to delete "${campaign.title}"? This action cannot be undone.`)) {
      return;
    }

    try {
      const token = localStorage.getItem('token');
      const authToken = localStorage.getItem('authToken');
      
      const headers = {
        'Content-Type': 'application/json',
      };
      
      if (token) headers['Authorization'] = `Bearer ${token}`;
      if (authToken) headers['X-Auth-Token'] = authToken;

      const response = await fetch(`http://localhost:8000/api/campaigns/${campaign.id}/`, {
        method: 'DELETE',
        headers,
        credentials: 'include',
      });

      const data = await response.json();

      if (data.success) {
        if (onDelete) onDelete(campaign.id);
        setShowDropdown(false);
      } else {
        alert(data.message || 'Failed to delete campaign');
      }
    } catch (error) {
      console.error('Error deleting campaign:', error);
      alert('Failed to delete campaign. Please try again.');
    }
  };
  
  return (
    <motion.div
      initial={{ y: 12, opacity: 0 }}
      whileInView={{ y: 0, opacity: 1 }}
      viewport={{ once: true }}
      transition={{ duration: 0.4 }}
      className="card overflow-hidden hover:shadow-lg transition-shadow cursor-pointer"
    >
      <div className="h-40 w-full bg-gradient-to-br from-primary/10 to-primary/20 flex items-center justify-center overflow-hidden">
        <div className="text-center">
          <div className="text-primary text-4xl font-bold mb-2">
            {campaign.title?.charAt(0) || 'C'}
          </div>
          <div className="text-primary/70 text-sm font-medium uppercase tracking-wider">
            {campaign.category || 'Campaign'}
          </div>
        </div>
      </div>
      <div className="p-4 space-y-3">
        <div className="flex items-start justify-between">
          <h3 className="text-lg font-semibold flex-1">{campaign.title}</h3>
          {showActions && (
            <div className="relative" ref={dropdownRef}>
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  setShowDropdown(!showDropdown);
                }}
                className="text-gray-400 hover:text-gray-600 p-1"
              >
                <MoreHorizontal size={20} />
              </button>
              
              {showDropdown && (
                <div className="absolute right-0 top-8 bg-white border border-gray-200 rounded-lg shadow-lg py-1 z-10 min-w-[120px]">
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      handleDelete();
                    }}
                    className="w-full px-4 py-2 text-left text-sm text-red-600 hover:bg-red-50 flex items-center gap-2"
                  >
                    <Trash2 size={16} />
                    Delete
                  </button>
                </div>
              )}
            </div>
          )}
        </div>
        <p className="text-gray-600 line-clamp-2">{campaign.description}</p>
        <div>
          <div className="text-center mb-3">
            <div className="text-2xl font-bold text-primary mb-1">
              ₹{parseFloat(raised).toLocaleString()}
            </div>
            <div className="text-sm text-gray-600">Total Raised</div>
          </div>
          
          <div className="bg-gradient-to-r from-primary/10 to-primary/20 rounded-lg p-3 text-center">
            <div className="text-xs text-primary font-medium mb-1">Making Impact</div>
            <div className="text-sm text-gray-700">
              Supporting {campaign.category} initiatives
            </div>
          </div>
        </div>
        <div className="flex gap-2">
          <Link 
            to={`/campaigns/${campaign.id}`}
            className="btn-outline flex-1 text-center"
          >
            View Details
          </Link>
          <Link 
            to={`/donate?campaign=${campaign.id}`}
            className="btn-primary flex-1 text-center"
          >
            Donate Now
          </Link>
        </div>
      </div>
    </motion.div>
  );
}
