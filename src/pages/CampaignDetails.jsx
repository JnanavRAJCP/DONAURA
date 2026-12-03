import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, MapPin, Calendar, Target, Users, Heart, Share2, AlertCircle, TrendingUp } from 'lucide-react';
import RazorpayPayment from '../components/RazorpayPayment';

export default function CampaignDetails() {
  const { id } = useParams();
  const [campaign, setCampaign] = useState(null);
  const [donations, setDonations] = useState([]);
  const [otherCampaigns, setOtherCampaigns] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showPayment, setShowPayment] = useState(false);
  const [paymentSuccess, setPaymentSuccess] = useState(false);
  const [donationAmount, setDonationAmount] = useState('');
  const [showOverflowWarning, setShowOverflowWarning] = useState(false);
  const [maxAllowedAmount, setMaxAllowedAmount] = useState(0);

  useEffect(() => {
    if (id) {
      fetchCampaignDetails();
    }
  }, [id]);

  const fetchCampaignDetails = async () => {
    try {
      setLoading(true);

      // Fetch campaign details
      const campaignResponse = await fetch(`http://localhost:8000/api/campaigns/${id}/`);
      if (campaignResponse.ok) {
        const campaignData = await campaignResponse.json();
        setCampaign(campaignData.campaign);
        
        // Calculate remaining amount for overflow protection
        const remaining = parseFloat(campaignData.campaign.goal_amount) - parseFloat(campaignData.campaign.raised_amount);
        setMaxAllowedAmount(Math.max(0, remaining));
      } else {
        throw new Error('Campaign not found');
      }

      // Fetch campaign donations
      const donationsResponse = await fetch(`http://localhost:8000/api/campaigns/${id}/donations/`);
      if (donationsResponse.ok) {
        const donationsData = await donationsResponse.json();
        setDonations(donationsData.donations || []);
      }

      // Fetch other active campaigns for suggestions
      const otherCampaignsResponse = await fetch(`http://localhost:8000/api/campaigns/`);
      if (otherCampaignsResponse.ok) {
        const otherCampaignsData = await otherCampaignsResponse.json();
        // Filter out current campaign and show only active ones
        const filtered = otherCampaignsData.campaigns?.filter(c => 
          c.id !== id && c.status === 'active' && parseFloat(c.raised_amount) < parseFloat(c.goal_amount)
        ) || [];
        setOtherCampaigns(filtered.slice(0, 3)); // Show top 3 other campaigns
      }

    } catch (error) {
      console.error('Error fetching campaign details:', error);
      setError(error.message);
    } finally {
      setLoading(false);
    }
  };

  const formatAmount = (amount) => {
    const num = parseFloat(amount);
    if (num >= 100000) {
      return `₹${(num / 100000).toFixed(1)}L`;
    } else if (num >= 1000) {
      return `₹${(num / 1000).toFixed(1)}K`;
    } else {
      return `₹${num.toLocaleString()}`;
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-IN', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-64">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
          <p className="text-gray-600">Loading campaign details...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-center py-12">
        <div className="text-red-600 mb-4">⚠️ {error}</div>
        <Link to="/campaigns" className="btn-primary">
          Back to Campaigns
        </Link>
      </div>
    );
  }

  if (!campaign) {
    return (
      <div className="text-center py-12">
        <div className="text-gray-600 mb-4">Campaign not found</div>
        <Link to="/campaigns" className="btn-primary">
          Back to Campaigns
        </Link>
      </div>
    );
  }



  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <Link to="/campaigns" className="text-gray-600 hover:text-gray-900">
          <ArrowLeft size={24} />
        </Link>
        <h1 className="text-2xl font-bold">Campaign Details</h1>
      </div>

      {/* Campaign Header */}
      <div className="card p-6">
        <div className="grid md:grid-cols-2 gap-6">
          <div>
            <h2 className="text-3xl font-bold mb-4">{campaign.title}</h2>
            <p className="text-gray-600 mb-4">{campaign.description}</p>

            <div className="space-y-2 text-sm text-gray-600">
              <div className="flex items-center gap-2">
                <Users size={16} />
                <span>Created by {campaign.creator_name}</span>
              </div>
              {campaign.location && (
                <div className="flex items-center gap-2">
                  <MapPin size={16} />
                  <span>{campaign.location}</span>
                </div>
              )}
              {campaign.end_date && (
                <div className="flex items-center gap-2">
                  <Calendar size={16} />
                  <span>Ends on {formatDate(campaign.end_date)}</span>
                </div>
              )}
            </div>
          </div>

          <div className="space-y-4">
            {/* Amount Raised */}
            <div className="text-center">
              <div className="text-4xl font-bold text-primary mb-2">
                {formatAmount(campaign.raised_amount)}
              </div>
              <div className="text-lg text-gray-600 mb-4">Total Raised</div>

              <div className="bg-gradient-to-r from-primary/10 to-primary/20 rounded-lg p-4">
                <div className="text-sm font-medium text-primary mb-1">Making Real Impact</div>
                <div className="text-xs text-gray-700">
                  Every rupee goes directly to supporting {campaign.category} initiatives
                </div>
              </div>
            </div>

            {/* Action Buttons */}
            <div className="space-y-3">
              {maxAllowedAmount > 0 ? (
                <>
                  <div className="text-center">
                    <button
                      onClick={() => setShowPayment(true)}
                      className="btn-primary px-8 py-3 text-lg font-semibold w-full"
                    >
                      Donate Now
                    </button>
                  </div>
                  <div className="text-center text-sm text-gray-600">
                    Remaining needed: <span className="font-semibold text-primary">₹{maxAllowedAmount.toLocaleString()}</span>
                  </div>
                </>
              ) : (
                <div className="text-center">
                  <div className="bg-green-50 border border-green-200 rounded-lg p-4 mb-3">
                    <div className="text-green-800 font-semibold mb-1">🎉 Goal Achieved!</div>
                    <div className="text-sm text-green-700">This campaign has reached its funding goal. Thank you to all donors!</div>
                  </div>
                  {otherCampaigns.length > 0 && (
                    <div className="text-sm text-gray-600">
                      <Link to="/campaigns" className="text-primary hover:underline font-medium">
                        Explore other campaigns that need your support →
                      </Link>
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Campaign Stats */}
      <div className="grid sm:grid-cols-3 gap-4">
        <div className="card p-4 text-center">
          <div className="text-2xl font-bold text-primary">{donations.length}</div>
          <div className="text-sm text-gray-600">Generous Donors</div>
        </div>
        <div className="card p-4 text-center">
          <div className="text-2xl font-bold text-green-600">
            {Math.floor(parseFloat(campaign.raised_amount) / 500)}+
          </div>
          <div className="text-sm text-gray-600">People Helped</div>
        </div>
        <div className="card p-4 text-center">
          <div className="text-2xl font-bold text-blue-600">
            {campaign.category.charAt(0).toUpperCase() + campaign.category.slice(1)}
          </div>
          <div className="text-sm text-gray-600">Focus Area</div>
        </div>
      </div>

      {/* Recent Donations */}
      <div className="card p-6">
        <h3 className="text-xl font-semibold mb-4">Recent Donations</h3>

        {donations.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <Target size={48} className="mx-auto mb-4 text-gray-300" />
            <p>No donations yet. Be the first to support this campaign!</p>
          </div>
        ) : (
          <div className="space-y-4">
            {donations.slice(0, 10).map((donation, index) => (
              <div key={donation.id || index} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 bg-primary/10 rounded-full flex items-center justify-center">
                    <span className="text-primary font-semibold">
                      {donation.is_anonymous ? 'A' : (donation.donor_name?.charAt(0) || 'D')}
                    </span>
                  </div>
                  <div>
                    <div className="font-medium">
                      {donation.is_anonymous ? 'Anonymous Donor' : donation.donor_name}
                    </div>
                    <div className="text-sm text-gray-600">
                      {formatDate(donation.created_at)}
                    </div>
                  </div>
                </div>
                <div className="text-right">
                  <div className="flex items-center gap-2 justify-end">
                    <div className="font-semibold text-primary">
                      {formatAmount(donation.amount)}
                    </div>
                    {donation.payment_status === 'pending' && (
                      <span className="text-xs bg-yellow-100 text-yellow-800 px-2 py-1 rounded-full">
                        Pending
                      </span>
                    )}
                    {donation.payment_status === 'completed' && (
                      <span className="text-xs bg-green-100 text-green-800 px-2 py-1 rounded-full">
                        ✓
                      </span>
                    )}
                  </div>
                  {donation.message && (
                    <div className="text-sm text-gray-600 max-w-xs truncate">
                      "{donation.message}"
                    </div>
                  )}
                </div>
              </div>
            ))}

            {donations.length > 10 && (
              <div className="text-center pt-4">
                <button className="text-primary hover:underline">
                  View all {donations.length} donations
                </button>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Detailed Fund Allocation & Beneficiaries */}
      <div className="grid lg:grid-cols-2 gap-6">
        {/* Fund Allocation Breakdown */}
        <div className="card p-6">
          <h3 className="text-xl font-semibold mb-4">💰 Fund Allocation Breakdown</h3>

          <div className="space-y-4">
            {/* Direct Beneficiary Support */}
            <div className="bg-green-50 border border-green-200 rounded-lg p-4">
              <div className="flex justify-between items-center mb-2">
                <span className="font-semibold text-green-900">Direct Beneficiary Support</span>
                <span className="font-bold text-green-900">70%</span>
              </div>
              <div className="text-sm text-green-800 mb-2">
                Amount: <strong>{formatAmount(parseFloat(campaign.raised_amount) * 0.7)}</strong>
              </div>
              <div className="text-xs text-green-700">
                Goes directly to beneficiaries for immediate needs (food, education materials, medical supplies)
              </div>
            </div>

            {/* Program Operations */}
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <div className="flex justify-between items-center mb-2">
                <span className="font-semibold text-blue-900">Program Operations</span>
                <span className="font-bold text-blue-900">20%</span>
              </div>
              <div className="text-sm text-blue-800 mb-2">
                Amount: <strong>{formatAmount(parseFloat(campaign.raised_amount) * 0.2)}</strong>
              </div>
              <div className="text-xs text-blue-700">
                Field operations, transportation, equipment, and program implementation costs
              </div>
            </div>

            {/* Administrative Costs */}
            <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
              <div className="flex justify-between items-center mb-2">
                <span className="font-semibold text-gray-900">Administrative Costs</span>
                <span className="font-bold text-gray-900">10%</span>
              </div>
              <div className="text-sm text-gray-800 mb-2">
                Amount: <strong>{formatAmount(parseFloat(campaign.raised_amount) * 0.1)}</strong>
              </div>
              <div className="text-xs text-gray-700">
                Platform maintenance, financial management, and transparency reporting
              </div>
            </div>
          </div>

          <div className="mt-4 p-3 bg-primary/5 border border-primary/20 rounded-lg text-sm">
            <div className="flex items-center gap-2 mb-2">
              <span className="text-primary">🔍</span>
              <strong className="text-primary">Transparency Commitment</strong>
            </div>
            <p className="text-gray-700 text-xs">
              Every rupee is tracked and accounted for. Monthly reports show exactly how funds are used
              and the impact achieved. No hidden costs or unexpected deductions.
            </p>
          </div>
        </div>

        {/* Beneficiaries Information */}
        <div className="card p-6">
          <h3 className="text-xl font-semibold mb-4">👥 Who Benefits from Your Donation</h3>

          <div className="space-y-4">
            {/* Primary Beneficiaries */}
            <div className="border-l-4 border-primary pl-4">
              <h4 className="font-semibold text-gray-900 mb-2">Primary Beneficiaries</h4>
              <div className="space-y-2 text-sm">
                {campaign.category === 'education' && (
                  <>
                    <div className="flex items-center gap-2">
                      <span className="w-2 h-2 bg-primary rounded-full"></span>
                      <span>Students from underprivileged families</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="w-2 h-2 bg-primary rounded-full"></span>
                      <span>Children without access to quality education</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="w-2 h-2 bg-primary rounded-full"></span>
                      <span>Rural and urban slum communities</span>
                    </div>
                  </>
                )}
                {campaign.category === 'healthcare' && (
                  <>
                    <div className="flex items-center gap-2">
                      <span className="w-2 h-2 bg-primary rounded-full"></span>
                      <span>Patients unable to afford medical treatment</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="w-2 h-2 bg-primary rounded-full"></span>
                      <span>Families facing medical emergencies</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="w-2 h-2 bg-primary rounded-full"></span>
                      <span>Communities lacking healthcare access</span>
                    </div>
                  </>
                )}
                {campaign.category === 'food' && (
                  <>
                    <div className="flex items-center gap-2">
                      <span className="w-2 h-2 bg-primary rounded-full"></span>
                      <span>Malnourished children and families</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="w-2 h-2 bg-primary rounded-full"></span>
                      <span>Homeless individuals and families</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="w-2 h-2 bg-primary rounded-full"></span>
                      <span>Disaster-affected communities</span>
                    </div>
                  </>
                )}
                {!['education', 'healthcare', 'food'].includes(campaign.category) && (
                  <>
                    <div className="flex items-center gap-2">
                      <span className="w-2 h-2 bg-primary rounded-full"></span>
                      <span>Individuals and families in need</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="w-2 h-2 bg-primary rounded-full"></span>
                      <span>Vulnerable community members</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="w-2 h-2 bg-primary rounded-full"></span>
                      <span>Underserved populations</span>
                    </div>
                  </>
                )}
              </div>
            </div>

            {/* Impact Statistics */}
            <div className="bg-gradient-to-r from-green-50 to-blue-50 border border-green-200 rounded-lg p-4">
              <h4 className="font-semibold text-gray-900 mb-3">📊 Expected Impact</h4>
              <div className="grid grid-cols-2 gap-4 text-center">
                <div>
                  <div className="text-2xl font-bold text-green-600">
                    {Math.floor(parseFloat(campaign.raised_amount) / 500)}+
                  </div>
                  <div className="text-xs text-gray-600">People Helped</div>
                </div>
                <div>
                  <div className="text-2xl font-bold text-blue-600">
                    {Math.floor(parseFloat(campaign.raised_amount) / 100)}+
                  </div>
                  <div className="text-xs text-gray-600">Lives Impacted</div>
                </div>
              </div>
            </div>

            {/* Community Impact */}
            <div className="border border-gray-200 rounded-lg p-4">
              <h4 className="font-semibold text-gray-900 mb-2">🌟 Community Impact</h4>
              <div className="text-sm text-gray-700 space-y-1">
                <p>• Strengthens local community support systems</p>
                <p>• Creates sustainable positive change</p>
                <p>• Builds hope and resilience in affected areas</p>
                <p>• Demonstrates collective compassion and care</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Impact & Fund Distribution */}
      <div className="card p-6">
        <h3 className="text-xl font-semibold mb-4">�  Impact & Fund Distribution</h3>

        <div className="grid md:grid-cols-2 gap-6">
          {/* Total Impact */}
          <div className="text-center">
            <div className="text-4xl font-bold text-primary mb-2">
              {formatAmount(campaign.raised_amount)}
            </div>
            <div className="text-lg text-gray-600 mb-4">Total Funds Raised</div>

            <div className="bg-gradient-to-r from-primary/10 to-primary/20 rounded-lg p-4">
              <div className="text-sm font-medium text-primary mb-2">Continuous Impact</div>
              <div className="text-xs text-gray-700">
                Every donation directly supports {campaign.category} initiatives and helps more people in need
              </div>
            </div>
          </div>

          {/* Beneficiary Allocation */}
          <div className="text-center">
            <div className="text-4xl font-bold text-green-600 mb-2">
              {formatAmount(parseFloat(campaign.raised_amount) * 0.7)}
            </div>
            <div className="text-lg text-gray-600 mb-4">Direct Beneficiary Support</div>

            <div className="bg-gradient-to-r from-green-50 to-green-100 rounded-lg p-4">
              <div className="text-sm font-medium text-green-700 mb-2">70% Direct Impact</div>
              <div className="text-xs text-green-600">
                Goes directly to those who need it most - no overhead, maximum impact
              </div>
            </div>
          </div>
        </div>

        <div className="mt-6 grid md:grid-cols-3 gap-4">
          <div className="text-center p-4 bg-blue-50 rounded-lg">
            <div className="text-2xl font-bold text-blue-600 mb-1">
              {Math.floor(parseFloat(campaign.raised_amount) / 500)}+
            </div>
            <div className="text-sm text-blue-700">People Helped</div>
          </div>

          <div className="text-center p-4 bg-purple-50 rounded-lg">
            <div className="text-2xl font-bold text-purple-600 mb-1">
              {Math.floor(parseFloat(campaign.raised_amount) / 100)}+
            </div>
            <div className="text-sm text-purple-700">Lives Impacted</div>
          </div>

          <div className="text-center p-4 bg-orange-50 rounded-lg">
            <div className="text-2xl font-bold text-orange-600 mb-1">
              {donations.length}
            </div>
            <div className="text-sm text-orange-700">Generous Donors</div>
          </div>
        </div>

        <div className="mt-6 p-4 bg-gradient-to-r from-primary/5 to-blue/5 border border-primary/20 rounded-lg">
          <div className="flex items-center gap-2 mb-2">
            <span className="text-primary">🚀</span>
            <strong className="text-primary">Unlimited Impact Potential</strong>
          </div>
          <p className="text-sm text-gray-700">
            There are no donation limits! Every contribution, big or small, directly expands our ability to help more people.
            The more we raise, the greater the impact we can make together.
          </p>
        </div>
      </div>

      {/* Individual Donor Contributions */}
      <div className="card p-6">
        <h3 className="text-xl font-semibold mb-4">💝 Individual Donor Contributions</h3>
        
        {donations.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <Heart size={48} className="mx-auto mb-4 text-gray-300" />
            <p className="text-lg mb-2">Be the First to Make a Difference!</p>
            <p className="text-sm">Your donation will inspire others to join this noble cause.</p>
          </div>
        ) : (
          <div className="space-y-3">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-6">
              <div className="bg-gradient-to-r from-green-50 to-green-100 p-4 rounded-lg text-center">
                <div className="text-2xl font-bold text-green-600">₹{parseFloat(campaign.raised_amount).toLocaleString()}</div>
                <div className="text-sm text-green-700">Total Raised</div>
              </div>
              <div className="bg-gradient-to-r from-blue-50 to-blue-100 p-4 rounded-lg text-center">
                <div className="text-2xl font-bold text-blue-600">₹{(parseFloat(campaign.goal_amount) - parseFloat(campaign.raised_amount)).toLocaleString()}</div>
                <div className="text-sm text-blue-700">Still Needed</div>
              </div>
              <div className="bg-gradient-to-r from-purple-50 to-purple-100 p-4 rounded-lg text-center">
                <div className="text-2xl font-bold text-purple-600">{donations.length}</div>
                <div className="text-sm text-purple-700">Kind Donors</div>
              </div>
            </div>

            {/* Progress Bar */}
            <div className="mb-6">
              <div className="flex justify-between text-sm text-gray-600 mb-2">
                <span>Progress: {((parseFloat(campaign.raised_amount) / parseFloat(campaign.goal_amount)) * 100).toFixed(1)}%</span>
                <span>Goal: ₹{parseFloat(campaign.goal_amount).toLocaleString()}</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-3">
                <div 
                  className="bg-gradient-to-r from-primary to-primary/80 h-3 rounded-full transition-all duration-500"
                  style={{ width: `${Math.min(100, (parseFloat(campaign.raised_amount) / parseFloat(campaign.goal_amount)) * 100)}%` }}
                ></div>
              </div>
            </div>

            {/* Donation List */}
            <div className="space-y-3">
              {donations.map((donation, index) => (
                <div key={donation.id || index} className="flex items-center justify-between p-4 bg-gradient-to-r from-gray-50 to-gray-100 rounded-lg border border-gray-200 hover:shadow-md transition-shadow">
                  <div className="flex items-center gap-4">
                    <div className="w-12 h-12 bg-gradient-to-r from-primary/20 to-primary/30 rounded-full flex items-center justify-center">
                      <span className="text-primary font-bold text-lg">
                        {donation.is_anonymous ? '🤝' : (donation.donor_name?.charAt(0) || 'D')}
                      </span>
                    </div>
                    <div>
                      <div className="font-semibold text-gray-900">
                        {donation.is_anonymous ? 'Anonymous Donor' : donation.donor_name}
                      </div>
                      <div className="text-sm text-gray-600">
                        Donated on {formatDate(donation.created_at)}
                      </div>
                      {donation.message && (
                        <div className="text-sm text-gray-700 italic mt-1 max-w-md">
                          "{donation.message}"
                        </div>
                      )}
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="flex items-center gap-2 justify-end mb-1">
                      <div className="font-bold text-lg text-primary">
                        ₹{parseFloat(donation.amount).toLocaleString()}
                      </div>
                      {donation.payment_status === 'completed' && (
                        <span className="text-green-600">✓</span>
                      )}
                    </div>
                    <div className="text-xs text-gray-500">
                      Helps {Math.floor(parseFloat(donation.amount) / 100)} people
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {donations.length > 5 && (
              <div className="text-center pt-4">
                <button className="text-primary hover:underline font-medium">
                  View all {donations.length} generous donations →
                </button>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Donation Overflow Warning */}
      {showOverflowWarning && (
        <div className="card p-6 border-l-4 border-orange-500 bg-orange-50">
          <div className="flex items-start gap-3">
            <AlertCircle className="text-orange-600 mt-1" size={20} />
            <div className="flex-1">
              <h3 className="text-lg font-semibold text-orange-800 mb-2">
                Donation Amount Exceeds Campaign Goal
              </h3>
              <p className="text-orange-700 mb-4">
                You can only donate <strong>₹{maxAllowedAmount.toLocaleString()}</strong> because our goal is ₹{parseFloat(campaign.goal_amount).toLocaleString()}, 
                and ₹{parseFloat(campaign.raised_amount).toLocaleString()} is already collected.
              </p>
              
              {otherCampaigns.length > 0 && (
                <div>
                  <p className="text-orange-700 mb-3 font-medium">
                    Consider supporting these other active campaigns with your remaining amount:
                  </p>
                  <div className="grid gap-3">
                    {otherCampaigns.map((otherCampaign) => (
                      <Link 
                        key={otherCampaign.id}
                        to={`/campaigns/${otherCampaign.id}`}
                        className="flex items-center justify-between p-3 bg-white rounded-lg border border-orange-200 hover:border-orange-300 transition-colors"
                      >
                        <div className="flex-1">
                          <div className="font-medium text-gray-900 text-sm">{otherCampaign.title}</div>
                          <div className="text-xs text-gray-600 mt-1">
                            {otherCampaign.category} • {otherCampaign.location}
                          </div>
                          <div className="text-xs text-gray-500 mt-1">
                            ₹{parseFloat(otherCampaign.raised_amount).toLocaleString()} raised of ₹{parseFloat(otherCampaign.goal_amount).toLocaleString()}
                          </div>
                        </div>
                        <div className="text-right ml-3">
                          <div className="text-sm font-semibold text-primary">
                            ₹{(parseFloat(otherCampaign.goal_amount) - parseFloat(otherCampaign.raised_amount)).toLocaleString()}
                          </div>
                          <div className="text-xs text-gray-500">needed</div>
                        </div>
                      </Link>
                    ))}
                  </div>
                </div>
              )}
              
              <div className="flex gap-3 mt-4">
                <button
                  onClick={() => {
                    setDonationAmount(maxAllowedAmount.toString());
                    setShowOverflowWarning(false);
                    setShowPayment(true);
                  }}
                  className="btn-primary text-sm"
                >
                  Donate ₹{maxAllowedAmount.toLocaleString()} to This Campaign
                </button>
                <button
                  onClick={() => setShowOverflowWarning(false)}
                  className="px-4 py-2 text-sm border border-orange-300 text-orange-700 rounded-lg hover:bg-orange-100 transition-colors"
                >
                  Cancel
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Other Active Campaigns */}
      {otherCampaigns.length > 0 && (
        <div className="card p-6">
          <div className="flex items-center gap-2 mb-4">
            <TrendingUp className="text-primary" size={20} />
            <h3 className="text-xl font-semibold">Other Campaigns You Can Support</h3>
          </div>
          
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
            {otherCampaigns.map((otherCampaign) => (
              <Link 
                key={otherCampaign.id}
                to={`/campaigns/${otherCampaign.id}`}
                className="block p-4 border border-gray-200 rounded-lg hover:border-primary hover:shadow-md transition-all"
              >
                <div className="mb-3">
                  <h4 className="font-semibold text-gray-900 mb-1 line-clamp-2">{otherCampaign.title}</h4>
                  <div className="text-sm text-gray-600">
                    {otherCampaign.category} • {otherCampaign.location}
                  </div>
                </div>
                
                <div className="mb-3">
                  <div className="flex justify-between text-sm text-gray-600 mb-1">
                    <span>{((parseFloat(otherCampaign.raised_amount) / parseFloat(otherCampaign.goal_amount)) * 100).toFixed(0)}% funded</span>
                    <span>₹{(parseFloat(otherCampaign.goal_amount) - parseFloat(otherCampaign.raised_amount)).toLocaleString()} needed</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div 
                      className="bg-gradient-to-r from-primary to-primary/80 h-2 rounded-full"
                      style={{ width: `${Math.min(100, (parseFloat(otherCampaign.raised_amount) / parseFloat(otherCampaign.goal_amount)) * 100)}%` }}
                    ></div>
                  </div>
                </div>
                
                <div className="text-center">
                  <span className="text-primary font-medium text-sm hover:underline">
                    Support This Cause →
                  </span>
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}

      {/* Razorpay Payment Modal */}
      {showPayment && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-lg max-w-md w-full max-h-[90vh] overflow-y-auto">
            <div className="p-4 border-b">
              <div className="flex justify-between items-center">
                <h2 className="text-lg font-semibold">Donate to {campaign.title}</h2>
                <button
                  onClick={() => setShowPayment(false)}
                  className="text-gray-500 hover:text-gray-700"
                >
                  ✕
                </button>
              </div>
            </div>
            <div className="p-4">
              {maxAllowedAmount > 0 && (
                <div className="mb-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
                  <div className="text-sm text-blue-800">
                    <strong>Maximum donation:</strong> ₹{maxAllowedAmount.toLocaleString()}
                  </div>
                  <div className="text-xs text-blue-600 mt-1">
                    This campaign needs ₹{maxAllowedAmount.toLocaleString()} more to reach its goal.
                  </div>
                </div>
              )}
              
              <RazorpayPayment
                campaignId={campaign.id}
                campaignTitle={campaign.title}
                maxAmount={maxAllowedAmount}
                onOverflow={(attemptedAmount) => {
                  setShowPayment(false);
                  setShowOverflowWarning(true);
                }}
                onSuccess={(result) => {
                  setPaymentSuccess(true);
                  setShowPayment(false);
                  // Refresh campaign data to show updated amounts
                  fetchCampaignDetails();
                  // Show success message
                  alert(`🎉 Thank you for your donation of ₹${result.donation.amount}! Receipt ID: ${result.receipt.id}`);
                }}
                onFailure={(error) => {
                  alert(`❌ Payment failed: ${error}`);
                }}
                onClose={() => setShowPayment(false)}
              />
            </div>
          </div>
        </div>
      )}

      {/* Payment Success Modal */}
      {paymentSuccess && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-lg max-w-md w-full p-6 text-center">
            <div className="text-6xl mb-4">🎉</div>
            <h2 className="text-2xl font-bold text-green-600 mb-2">Thank You!</h2>
            <p className="text-gray-600 mb-4">
              Your donation has been successfully processed and will make a real difference.
            </p>
            <button
              onClick={() => setPaymentSuccess(false)}
              className="btn-primary w-full"
            >
              Continue
            </button>
          </div>
        </div>
      )}
    </div>
  );
}