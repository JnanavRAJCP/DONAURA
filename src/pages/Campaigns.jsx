import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import CampaignCard from "../components/CampaignCard";

export default function Campaigns() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [campaigns, setCampaigns] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  // Check if user can create campaigns (Admin or verified NGO)
  const isAdmin = user?.role === 'Admin';
  const isVerifiedNGO = (user?.role === 'NGO' || user?.role === 'Benificiary') && user?.profile?.status === 'active';
  const isPendingNGO = (user?.role === 'NGO' || user?.role === 'Benificiary') && user?.profile?.status === 'pending';
  const canCreateCampaign = isAdmin || isVerifiedNGO;

  // Fetch campaigns from API
  useEffect(() => {
    const fetchCampaigns = async () => {
      try {
        setLoading(true);
        const response = await fetch('http://localhost:8000/api/campaigns/');
        
        if (response.ok) {
          const data = await response.json();
          setCampaigns(data.campaigns || []);
        } else {
          console.error('Failed to fetch campaigns');
          setCampaigns([]);
        }
      } catch (error) {
        console.error('Error fetching campaigns:', error);
        setError('Failed to load campaigns');
        setCampaigns([]);
      } finally {
        setLoading(false);
      }
    };

    fetchCampaigns();
  }, []);

  const handleCampaignDeleted = (campaignId) => {
    setCampaigns(prev => prev.filter(c => c.id !== campaignId));
  };

  // Check if user can delete a specific campaign
  const canDeleteCampaign = (campaign) => {
    if (isAdmin) return true; // Admins can delete any campaign
    if (user?.username && campaign.creator_username === user.username) return true; // Campaign creator can delete
    return false;
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Active Campaigns</h1>
          <p className="text-gray-600">Discover and support meaningful causes</p>
        </div>
        <div className="flex flex-col items-end gap-2">
          {canCreateCampaign && (
            <button 
              onClick={() => navigate('/create-campaign')}
              className="bg-primary text-white px-6 py-2 rounded-lg hover:bg-primary/90 transition-colors font-medium"
            >
              + Create Campaign
            </button>
          )}
          {isPendingNGO && (
            <div className="text-sm text-amber-600 bg-amber-50 px-3 py-2 rounded-lg border border-amber-200">
              <strong>⏳ Verification Pending:</strong> Your NGO account is awaiting admin approval
            </div>
          )}
        </div>
      </div>
      
      {loading ? (
        <div className="flex items-center justify-center py-12">
          <div className="text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
            <p className="text-gray-600">Loading campaigns...</p>
          </div>
        </div>
      ) : error ? (
        <div className="text-center py-12">
          <div className="text-red-600 mb-4">⚠️ {error}</div>
          <button 
            onClick={() => window.location.reload()} 
            className="btn-primary"
          >
            Try Again
          </button>
        </div>
      ) : campaigns.length === 0 ? (
        <div className="text-center py-12">
          <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg className="w-8 h-8 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 20H5a2 2 0 01-2-2V6a2 2 0 012-2h10a2 2 0 012 2v1m2 13a2 2 0 01-2-2V7m2 13a2 2 0 002-2V9a2 2 0 00-2-2h-2m-4-3v6m0 0l-3-3m3 3l3-3" />
            </svg>
          </div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">No campaigns yet</h3>
          <p className="text-gray-500 mb-4">
            {canCreateCampaign 
              ? "Be the first to create a campaign and start making a difference!"
              : "Check back soon for new campaigns to support."
            }
          </p>
          {canCreateCampaign && (
            <button 
              onClick={() => navigate('/create-campaign')}
              className="bg-primary text-white px-6 py-3 rounded-lg hover:bg-primary/90 transition-colors font-medium"
            >
              + Create First Campaign
            </button>
          )}
        </div>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {campaigns.map(c => (
            <CampaignCard 
              key={c.id} 
              campaign={c} 
              onDelete={handleCampaignDeleted}
              showActions={canDeleteCampaign(c)}
            />
          ))}
        </div>
      )}
    </div>
  );
}
