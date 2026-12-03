import { useState, useEffect } from "react";
import DashboardWidget from "../components/DashboardWidget";

export default function Dashboard() {
  const [stats, setStats] = useState({
    totalRaised: 0,
    totalDonations: 0,
    activeCampaigns: 0,
    totalDonors: 0,
    receiptsGenerated: 0,
    loading: true
  });
  const [recentActivity, setRecentActivity] = useState([]);

  useEffect(() => {
    fetchDashboardStats();
  }, []);

  const fetchDashboardStats = async () => {
    try {
      const token = localStorage.getItem('token');
      const authToken = localStorage.getItem('authToken');

      const headers = {
        'Content-Type': 'application/json',
      };

      if (token) headers['Authorization'] = `Bearer ${token}`;
      if (authToken) headers['X-Auth-Token'] = authToken;

      const response = await fetch('http://localhost:8000/api/dashboard/stats/', {
        headers,
        credentials: 'include',
      });

      if (response.ok) {
        const data = await response.json();
        if (data.success) {
          setStats({
            totalRaised: data.stats.total_raised || 0,
            totalDonations: data.stats.total_donations || 0,
            activeCampaigns: data.stats.active_campaigns || 0,
            totalDonors: data.stats.total_donors || 0,
            receiptsGenerated: data.stats.total_receipts || 0,
            loading: false
          });

          // Set recent activity based on real data
          const activities = [];
          if (data.stats.active_campaigns > 0) {
            activities.push(`${data.stats.active_campaigns} active campaigns running`);
          }
          if (data.stats.total_raised > 0) {
            const formattedAmount = data.stats.total_raised >= 100000 
              ? `₹${(data.stats.total_raised / 100000).toFixed(2)}L`
              : data.stats.total_raised >= 1000
              ? `₹${(data.stats.total_raised / 1000).toFixed(2)}K`
              : `₹${data.stats.total_raised.toLocaleString()}`;
            activities.push(`${formattedAmount} total raised`);
          }
          if (data.stats.total_donors > 0) {
            activities.push(`${data.stats.total_donors} unique donors`);
          }
          if (activities.length === 0) {
            activities.push('Platform ready for new campaigns and donations');
          }
          setRecentActivity(activities);
        }
      } else {
        throw new Error('Failed to fetch dashboard stats');
      }
    } catch (error) {
      console.error('Error fetching dashboard stats:', error);
      setStats({
        totalRaised: 0,
        totalDonations: 0,
        activeCampaigns: 0,
        totalDonors: 0,
        receiptsGenerated: 0,
        loading: false
      });
      setRecentActivity(['Dashboard ready - no data yet']);
    }
  };

  const formatAmount = (amount) => {
    if (amount >= 100000) {
      return `₹${(amount / 100000).toFixed(1)}L`;
    } else if (amount >= 1000) {
      return `₹${(amount / 1000).toFixed(1)}K`;
    } else {
      return `₹${amount}`;
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Admin Dashboard</h1>
        <button
          onClick={fetchDashboardStats}
          className="bg-primary text-white px-4 py-2 rounded-lg text-sm hover:bg-primary/90 transition-colors"
        >
          Refresh Data
        </button>
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <DashboardWidget
          title="Total Raised"
          value={stats.loading ? "Loading..." : formatAmount(stats.totalRaised)}
          sub={stats.totalRaised === 0 ? "No donations yet" : "From all campaigns"}
        />
        <DashboardWidget
          title="Active Campaigns"
          value={stats.loading ? "..." : stats.activeCampaigns.toString()}
          sub={stats.activeCampaigns === 0 ? "Ready for new campaigns" : "Currently running"}
        />
        <DashboardWidget
          title="Total Donors"
          value={stats.loading ? "..." : stats.totalDonors.toString()}
          sub={stats.totalDonors === 0 ? "No donors yet" : "Unique contributors"}
        />
        <DashboardWidget
          title="Receipts Generated"
          value={stats.loading ? "..." : stats.receiptsGenerated.toString()}
          sub={stats.receiptsGenerated === 0 ? "No receipts yet" : "Tax receipts issued"}
        />
      </div>

      <div className="card p-5">
        <h2 className="text-lg font-semibold mb-2">Platform Status</h2>
        {recentActivity.length > 0 ? (
          <ul className="text-gray-700 list-disc ml-6 space-y-1">
            {recentActivity.map((activity, index) => (
              <li key={index}>{activity}</li>
            ))}
          </ul>
        ) : (
          <p className="text-gray-500">Loading platform status...</p>
        )}
      </div>
    </div>
  );
}
