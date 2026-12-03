import { useState, useEffect } from "react";
import { useSearchParams, Link } from "react-router-dom";
import { AlertTriangle, ArrowRight } from "lucide-react";
import RazorpayPayment from "../components/RazorpayPayment";

export default function Donate() {
  const [searchParams] = useSearchParams();
  const preselectedCampaign = searchParams.get('campaign');
  
  const [form, setForm] = useState({ name: "", email: "", amount: "", campaign: "", message: "" });
  const [submitted, setSubmitted] = useState(false);
  const [shareToSocial, setShareToSocial] = useState(true);
  const [campaigns, setCampaigns] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);
  const [selectedCampaignDetails, setSelectedCampaignDetails] = useState(null);

  const [receiptId, setReceiptId] = useState(null);
  const [emailSent, setEmailSent] = useState(false);
  const [showPayment, setShowPayment] = useState(false);
  const [paymentSuccess, setPaymentSuccess] = useState(false);

  // Fetch campaigns from API
  useEffect(() => {
    const fetchCampaigns = async () => {
      try {
        setLoading(true);
        const response = await fetch('http://localhost:8000/api/campaigns/');
        
        if (response.ok) {
          const data = await response.json();
          setCampaigns(data.campaigns || []);
          
          // If there's a preselected campaign, set it
          if (preselectedCampaign && data.campaigns) {
            const campaign = data.campaigns.find(c => c.id === preselectedCampaign);
            if (campaign) {
              setForm(prev => ({ ...prev, campaign: campaign.title }));
              setSelectedCampaignDetails(campaign);
            }
          }
        } else {
          console.error('Failed to fetch campaigns');
          setCampaigns([]);
        }
      } catch (error) {
        console.error('Error fetching campaigns:', error);
        setCampaigns([]);
      } finally {
        setLoading(false);
      }
    };

    fetchCampaigns();
  }, [preselectedCampaign]);

  // No donation limits - users can donate any amount



  const onChange = (e) => {
    const { name, value } = e.target;
    setForm({ ...form, [name]: value });
    
    // Update selected campaign details when campaign changes
    if (name === 'campaign') {
      const campaign = campaigns.find(c => c.title === value);
      setSelectedCampaignDetails(campaign);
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

  const handleSuggestedDonation = (campaign, amount) => {
    setForm(prev => ({
      ...prev,
      campaign: campaign.title,
      amount: amount.toString()
    }));
    setSelectedCampaignDetails(campaign);
  };
  const onSubmit = async (e) => {
    e.preventDefault();
    setError(null);

    // Validate form
    if (!form.name || !form.email || !form.amount || !form.campaign) {
      setError('Please fill in all required fields');
      return;
    }

    // Find the selected campaign
    const selectedCampaign = campaigns.find(c => c.title === form.campaign);
    if (!selectedCampaign) {
      setError('Please select a valid campaign');
      return;
    }

    // Open Razorpay payment modal
    setShowPayment(true);
  };

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div className="card p-6">
        <h1 className="text-2xl font-bold mb-4">Make a Donation</h1>

        <div className="mb-6">
          <h3 className="text-lg font-semibold mb-3">Quick Amount Selection</h3>
          <div className="flex gap-2 mb-4">
            {[500, 1000, 2500, 5000].map(v => (
              <button key={v} type="button" className="btn-outline text-sm" onClick={() => setForm({ ...form, amount: String(v) })}>₹{v}</button>
            ))}
          </div>
        </div>
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-600 px-4 py-3 rounded-lg mb-4">
            {error}
          </div>
        )}

        <form onSubmit={onSubmit} className="space-y-4">
          <div className="grid sm:grid-cols-2 gap-4">
            <input className="border rounded-xl px-3 py-2" placeholder="Your Name" name="name" value={form.name} onChange={onChange} required />
            <input type="email" className="border rounded-xl px-3 py-2" placeholder="Email" name="email" value={form.email} onChange={onChange} required />
          </div>
          
          <div className="grid sm:grid-cols-2 gap-4">
            <select className="border rounded-xl px-3 py-2" name="campaign" value={form.campaign} onChange={onChange} required>
              <option value="" disabled>
                {loading ? "Loading campaigns..." : campaigns.length === 0 ? "No campaigns available" : "Select a campaign"}
              </option>
              {campaigns.map(c => (
                <option key={c.id} value={c.title}>{c.title}</option>
              ))}
            </select>
            <input type="number" min="1" className="border rounded-xl px-3 py-2" placeholder="Amount (₹)" name="amount" value={form.amount} onChange={onChange} required />
          </div>

          {/* Campaign Details */}
          {selectedCampaignDetails && (
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <h4 className="font-semibold text-blue-900 mb-2">{selectedCampaignDetails.title}</h4>
              <div className="text-sm text-blue-800 space-y-1">
                <div>Raised: {formatAmount(selectedCampaignDetails.raised_amount)}</div>
                <div className="text-xs text-blue-700 mt-2">
                  Every donation makes a direct impact on this cause
                </div>
              </div>
            </div>
          )}



          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" checked={shareToSocial} onChange={(e) => setShareToSocial(e.target.checked)} />
            Share this donation on Social feed
          </label>
          
          <textarea 
            className="border rounded-xl px-3 py-2 w-full" 
            rows="3" 
            placeholder="Message (optional)"
            name="message"
            value={form.message}
            onChange={onChange}
          ></textarea>
          
          <button 
            type="submit"
            className="btn-primary w-full"
            disabled={submitting}
          >
            Pay with Razorpay
          </button>
        </form>
      </div>

      {submitted && (
        <div className="card p-4">
          <div className="p-4 rounded-xl bg-green-50 border border-green-200 text-green-800 space-y-3">
            <div className="font-semibold text-lg">🎉 Thank you for your generosity!</div>
            
            <div className="space-y-1">
              <div className="text-sm text-green-900">Campaign: <span className="font-medium">{form.campaign || '—'}</span></div>
              <div className="text-sm text-green-900">Amount: <span className="font-medium">₹{form.amount || '—'}</span></div>
              {receiptId && (
                <div className="text-sm text-green-900">Receipt ID: <span className="font-medium">#{receiptId}</span></div>
              )}
            </div>
            
            <div className="border-t border-green-200 pt-3 space-y-2">
              {emailSent ? (
                <div className="flex items-center gap-2 text-sm text-green-800">
                  <span className="text-green-600">📧</span>
                  <span>Receipt sent to your email address</span>
                  <span className="text-green-600">✅</span>
                </div>
              ) : (
                <div className="flex items-center gap-2 text-sm text-amber-700 bg-amber-50 p-2 rounded border border-amber-200">
                  <span className="text-amber-600">⚠️</span>
                  <span>Receipt email could not be sent. Please contact support.</span>
                </div>
              )}
              
              {shareToSocial ? (
                <div className="text-xs text-green-700">Shared to Social feed ✅</div>
              ) : (
                <div className="text-xs text-green-700">Not shared to Social feed</div>
              )}
            </div>
            
            <div className="text-xs text-green-600 bg-green-100 p-2 rounded">
              💡 Keep your receipt for tax purposes. You can also view your donation history in your account.
            </div>
          </div>
        </div>
      )}

      {/* Razorpay Payment Modal */}
      {showPayment && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-lg max-w-md w-full max-h-[90vh] overflow-y-auto">
            <div className="p-4 border-b">
              <div className="flex justify-between items-center">
                <h2 className="text-lg font-semibold">Pay with Razorpay</h2>
                <button
                  onClick={() => setShowPayment(false)}
                  className="text-gray-500 hover:text-gray-700"
                >
                  ✕
                </button>
              </div>
            </div>
            <div className="p-4">
              <RazorpayPayment
                campaignId={campaigns.find(c => c.title === form.campaign)?.id}
                campaignTitle={form.campaign}
                initialData={{
                  amount: form.amount,
                  donor_name: form.name,
                  donor_email: form.email,
                  donor_phone: '',
                  message: form.message,
                  is_anonymous: false
                }}
                onSuccess={(result) => {
                  setPaymentSuccess(true);
                  setShowPayment(false);
                  setSubmitted(true);
                  setReceiptId(result.receipt.id);
                  setEmailSent(true);
                  
                  // Add to social feed if requested
                  if (shareToSocial) {
                    try {
                      const posts = JSON.parse(localStorage.getItem('social_posts') || '[]');
                      const email = localStorage.getItem('currentUserEmail') || 'Anonymous';
                      const text = `Donated ₹${form.amount} to '${form.campaign}'`;
                      const newPost = { id: Date.now(), user: email, type: 'donation', text, likes: 0, ts: Date.now() };
                      const next = [newPost, ...posts];
                      localStorage.setItem('social_posts', JSON.stringify(next));
                    } catch {}
                  }
                }}
                onFailure={(error) => {
                  setError(`Payment failed: ${error}`);
                  setShowPayment(false);
                }}
                onClose={() => setShowPayment(false)}
              />
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
