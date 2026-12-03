import { useState, useEffect, useRef } from 'react';
import { Send, Bot, User, Sparkles } from 'lucide-react';
import { authAPI } from '../utils/auth';

export default function FAQs() {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [currentUser, setCurrentUser] = useState(null);
  const [isTyping, setIsTyping] = useState(false);
  const [campaigns, setCampaigns] = useState([]);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    // Get current user info
    const user = authAPI.getCurrentUser();
    setCurrentUser(user);
    
    // Fetch campaigns data for chatbot context
    fetchCampaigns();
    
    // Add welcome message
    setMessages([
      {
        id: 1,
        type: 'bot',
        text: `Hello ${user?.first_name || 'there'}! 🤖 I'm DONAURA Chatbot. I can help you with anything about our platform - campaigns, donations, features, and more. What would you like to know?`,
        timestamp: new Date()
      }
    ]);
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  const fetchCampaigns = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/campaigns/');
      if (response.ok) {
        const data = await response.json();
        setCampaigns(data.campaigns || []);
      }
    } catch (error) {
      console.error('Error fetching campaigns:', error);
    }
  };

  const fetchDonationStats = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/donations/stats/');
      if (response.ok) {
        const stats = await response.json();
        return stats;
      }
    } catch (error) {
      console.error('Error fetching donation stats:', error);
      return null;
    }
  };

  const calculateCommunityImpact = (campaigns, totalRaised) => {
    // Realistic impact ratios by category (cost per person helped)
    const impactRatios = {
      education: 300,    // ₹300 per student per month
      healthcare: 150,   // ₹150 per medical treatment
      food: 50,          // ₹50 per meal/person
      environment: 200,  // ₹200 per environmental unit
      disaster: 100,     // ₹100 per emergency support
      sports: 400,       // ₹400 per sports equipment/training
      other: 250         // ₹250 average for other causes
    };

    let totalPeopleHelped = 0;
    let categoryBreakdown = '';
    
    // Calculate impact by category
    const categoryStats = {};
    campaigns.forEach(campaign => {
      const category = campaign.category || 'other';
      const raised = parseFloat(campaign.raised_amount || 0);
      const ratio = impactRatios[category] || 250;
      const peopleHelped = Math.floor(raised / ratio);
      
      if (!categoryStats[category]) {
        categoryStats[category] = { raised: 0, peopleHelped: 0, campaigns: 0 };
      }
      
      categoryStats[category].raised += raised;
      categoryStats[category].peopleHelped += peopleHelped;
      categoryStats[category].campaigns += 1;
      totalPeopleHelped += peopleHelped;
    });

    // Generate category breakdown text
    Object.entries(categoryStats).forEach(([category, stats]) => {
      const categoryName = category.charAt(0).toUpperCase() + category.slice(1);
      categoryBreakdown += `• **${categoryName}**: ${stats.peopleHelped} people helped (₹${stats.raised.toLocaleString()} raised)\n`;
    });

    return {
      peopleHelped: totalPeopleHelped,
      categoryBreakdown,
      totalRaised
    };
  };

  const generateChatbotResponse = async (userInput) => {
    const input = userInput.toLowerCase();
    const userName = currentUser?.first_name || 'there';
    let responseText = '';

    // Greeting responses
    if (input.includes('hi') || input.includes('hello') || input.includes('hey') || input.includes('start')) {
      responseText = `Hello ${userName}! 🤖 I'm your DONAURA Chatbot. I have complete knowledge about our platform and can help you with:

🎯 **What I can help with:**
• 💰 **Donations** - How to donate, payment methods, limits
• 🏥 **Campaigns** - Browse campaigns, create campaigns, categories
• 🧾 **Receipts** - Tax receipts, download receipts, email receipts
• 👥 **Accounts** - Registration, login, NGO verification
• 📊 **Impact** - Track your donations, see community impact
• 🔒 **Security** - Payment security, account safety
• ❓ **General** - Any other questions about DONAURA

Just ask me anything! For example:
"Tell me about campaigns" or "How do I donate?" or "Show me impact statistics"`;

    // Campaign-related queries
    } else if (input.includes('campaign') || input.includes('cause') || input.includes('charity')) {
      const totalRaised = campaigns.reduce((sum, c) => sum + parseFloat(c.raised_amount || 0), 0);
      
      responseText = `🏥 **DONAURA Campaigns:**

📊 **Current Statistics:**
• **${campaigns.length} Total Campaigns** available
• **${campaigns.length} Active Campaigns** accepting donations
• **₹${totalRaised.toLocaleString()} Total Raised** across all campaigns

🎯 **Campaign Categories:**
• **Education** - Support students and schools
• **Healthcare** - Medical treatments and equipment
• **Food Security** - Meals and nutrition programs
• **Environment** - Tree planting and conservation
• **Emergency Relief** - Disaster response and aid

💡 **How to Browse Campaigns:**
1. Visit the "Campaigns" page from the menu
2. Filter by category or search by keywords
3. Click on any campaign to see full details
4. Donate directly with secure payment options

Would you like me to tell you about a specific campaign category or help you with donations?`;

    // Donation-related queries
    } else if (input.includes('donat') || input.includes('give') || input.includes('contribute') || input.includes('pay')) {
      responseText = `💰 **DONAURA Donation System:**

🚀 **Unlimited Donations:**
• **No Maximum Limits** - Donate any amount above ₹10
• **No Restrictions** - Support multiple campaigns
• **Exceed Targets** - Campaigns can go beyond goals for more impact

💳 **Payment Methods (via Razorpay):**
• **Credit/Debit Cards** - Visa, Mastercard, RuPay
• **UPI** - Google Pay, PhonePe, Paytm, BHIM
• **Net Banking** - All major banks supported
• **Digital Wallets** - Paytm, Mobikwik, etc.

📋 **Donation Process:**
1. **Browse** campaigns on the Campaigns page
2. **Select** a campaign that resonates with you
3. **Choose** your donation amount (minimum ₹10)
4. **Pay** securely through Razorpay gateway
5. **Receive** instant email receipt for tax purposes

🧾 **Instant Benefits:**
• Email receipt within seconds
• Tax deduction documentation
• Real-time campaign progress updates
• Impact tracking and transparency

Ready to make a difference? Visit our Campaigns page to start donating!`;

    // Receipt and tax-related queries
    } else if (input.includes('receipt') || input.includes('tax') || input.includes('download') || input.includes('email')) {
      responseText = `🧾 **DONAURA Receipt System:**

📧 **Automatic Email Receipts:**
• **Instant Delivery** - Sent within seconds of donation
• **Professional Format** - Complete donation details
• **Tax Information** - Ready for tax deduction claims
• **Secure Storage** - Permanent email record

📄 **Receipt Contents:**
• Donation amount and date
• Campaign details and beneficiary
• Transaction ID and payment method
• Tax deduction eligibility information
• DONAURA platform verification

💾 **Access Your Receipts:**
• **Email** - Check your registered email inbox
• **Download** - PDF format for easy storage
• **Resend** - Contact support if you need duplicates

🏛️ **Tax Benefits:**
• Eligible for tax deductions under applicable laws
• Keep receipts for tax filing
• Professional format accepted by tax authorities

Need help accessing a specific receipt? Let me know your donation details!`;

    // Account and registration queries
    } else if (input.includes('account') || input.includes('register') || input.includes('login') || input.includes('signup') || input.includes('ngo') || input.includes('verification')) {
      responseText = `👥 **DONAURA Account System:**

🆕 **Account Types:**

**1. Individual Donor Account:**
• Quick registration with Gmail
• OTP email verification required
• Instant access to donate and browse
• Social feed participation

**2. NGO/Organization Account:**
• Register as "Beneficiary" 
• Admin verification required
• Create and manage campaigns
• Receive donations and track progress

🔐 **Registration Process:**
1. **Visit** Register page
2. **Choose** account type (Individual or NGO)
3. **Fill** details (Gmail required)
4. **Verify** email with OTP code
5. **Complete** profile setup

✅ **NGO Verification:**
• Submit organization credentials
• Admin review process (24-48 hours)
• Verification ensures donor trust
• Only verified NGOs can create campaigns

🔑 **Login Features:**
• Secure password authentication
• Password reset via email
• Remember login option
• Real-time authentication status

Need help with registration or having login issues? I can guide you through the process!`;

    // Impact and statistics queries
    } else if (input.includes('impact') || input.includes('statistic') || input.includes('help') || input.includes('people') || input.includes('community')) {
      const stats = await fetchDonationStats();
      const impact = calculateCommunityImpact(campaigns, stats?.total_raised || 0);
      
      responseText = `📊 **DONAURA Community Impact:**

🎯 **Real-Time Impact Statistics:**
• **${impact.peopleHelped.toLocaleString()} People Helped** across all campaigns
• **₹${impact.totalRaised.toLocaleString()} Total Raised** by our community
• **${campaigns.length} Active Campaigns** making a difference

📈 **Category-wise Impact:**
${impact.categoryBreakdown}

💡 **How We Calculate Impact:**
• **Education**: ₹300 helps 1 student for 1 month
• **Healthcare**: ₹150 provides 1 medical treatment
• **Food Security**: ₹50 provides meals for 1 person
• **Environment**: ₹200 plants trees/conservation unit
• **Emergency Relief**: ₹100 provides emergency support

🌟 **Your Donation Impact:**
Every rupee you donate creates measurable change:
• **₹100** = 2 meals OR medical support for 1 person
• **₹500** = 10 meals OR 3 medical treatments
• **₹1000** = 20 meals OR 6 treatments OR 3 days education

The more you give, the more lives we touch together! 💝`;

    // Security and safety queries
    } else if (input.includes('secur') || input.includes('safe') || input.includes('protect') || input.includes('privacy')) {
      responseText = `🔒 **DONAURA Security & Safety:**

💳 **Payment Security:**
• **Razorpay Integration** - Bank-grade security
• **SSL Encryption** - All data encrypted in transit
• **No Card Storage** - We never store payment details
• **PCI Compliance** - Industry security standards

🛡️ **Account Protection:**
• **Email OTP Verification** - Secure registration
• **Password Encryption** - Secure password storage
• **Session Management** - Automatic logout protection
• **Role-based Access** - Proper permission controls

🔐 **Privacy Protection:**
• **Gmail Requirement** - Verified email addresses only
• **Data Encryption** - Personal information protected
• **Secure Communication** - All API calls encrypted
• **No Spam** - Only essential notifications sent

✅ **Trust Indicators:**
• **NGO Verification** - Admin-verified organizations only
• **Transparent Tracking** - Real-time fund allocation
• **Instant Receipts** - Immediate transaction confirmation
• **Professional Platform** - Legitimate donation system

Your security is our top priority. All transactions are protected by multiple layers of security! 🛡️`;

    // Platform features and general info
    } else if (input.includes('feature') || input.includes('platform') || input.includes('donaura') || input.includes('about')) {
      responseText = `🌟 **DONAURA Platform Features:**

💰 **Core Features:**
• 🎯 **Unlimited Donations** - No caps, maximum impact
• 🏥 **Verified Campaigns** - Only legitimate NGOs
• 💳 **Secure Payments** - Razorpay integration
• 📧 **Instant Receipts** - Email receipts for tax purposes
• 📊 **Real-time Tracking** - See your impact immediately
• 🤖 **Chatbot** - That's me! Always here to help
• 📱 **Social Feed** - Share and see donation stories
• 🔍 **Transparency** - Complete fund allocation visibility

👥 **User Types:**
• **Individual Donors** - Browse and donate to causes
• **NGOs/Organizations** - Create and manage campaigns
• **Administrators** - Verify NGOs and manage platform

🎨 **User Experience:**
• **Responsive Design** - Works on all devices
• **Easy Navigation** - Intuitive interface
• **Quick Registration** - Gmail-based signup
• **Real-time Updates** - Live campaign progress
• **Professional UI** - Clean, modern design

🚀 **Advanced Features:**
• **Multi-payment Options** - Cards, UPI, Banking, Wallets
• **Campaign Categories** - Education, Health, Food, Environment
• **Impact Calculations** - See exactly how many people helped
• **Social Integration** - Community engagement features
• **Admin Dashboard** - Complete platform management

DONAURA makes giving easy, secure, and impactful! 🎉`;

    // Help and general queries
    } else if (input.includes('help') || input.includes('support') || input.includes('contact')) {
      responseText = `🤖 **DONAURA Chatbot Help:**

💬 **I can help you with:**
• **Donations** - Process, limits, payment methods
• **Campaigns** - Browse, create, manage campaigns
• **Accounts** - Registration, login, verification
• **Receipts** - Tax receipts, downloads, email issues
• **Security** - Payment safety, account protection
• **Impact** - Track donations, community statistics
• **Features** - Platform capabilities and navigation

🎯 **Quick Commands:**
• "Tell me about campaigns"
• "How do I donate?"
• "Show me impact statistics"
• "Help with registration"
• "Payment security info"
• "Receipt problems"

📞 **Additional Support:**
• **Email**: support@donaura.com
• **Platform**: Use contact form
• **Response Time**: 24-48 hours
• **Emergency**: Critical issues prioritized

💡 **Tips for Better Help:**
• Be specific about your question
• Mention error messages if any
• Include relevant details (campaign names, amounts, etc.)
• Ask follow-up questions for clarification

I'm here 24/7 to help you make the most of DONAURA! What would you like to know? 🌟`;

    // Default response for unrecognized queries
    } else {
      const userInput = input.charAt(0).toUpperCase() + input.slice(1);
      responseText = `🤔 I understand you're asking about "${userInput}".

As your DONAURA Chatbot, I can help you with:

🎯 **Platform Information:**
• Donation process and payment methods
• Campaign browsing and creation
• Account registration and verification
• Receipt generation and tax information
• Security features and privacy protection
• Impact tracking and community statistics

💡 **Try asking me:**
• "How do I make a donation?"
• "Tell me about available campaigns"
• "Help me create an account"
• "Show me platform security features"
• "What's my donation impact?"

Or be more specific about what you'd like to know about DONAURA! I have complete knowledge about our platform and I'm here to help. 🤖✨`;
    }

    return responseText;
  };

  const quickSuggestions = [
    "Tell me about campaigns",
    "How do I donate?",
    "Show impact statistics",
    "Help with registration",
    "Payment security info"
  ];

  const handleQuickSuggestion = (suggestion) => {
    setInputMessage(suggestion);
    handleSendMessage(suggestion);
  };

  const handleSendMessage = async (messageText = null) => {
    const message = messageText || inputMessage.trim();
    if (!message) return;

    // Add user message
    const userMessage = {
      id: Date.now(),
      type: 'user',
      text: message,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsTyping(true);

    // Simulate typing delay and generate response
    setTimeout(async () => {
      const botResponse = await generateChatbotResponse(message);
      const botMessage = {
        id: Date.now() + 1,
        type: 'bot',
        text: botResponse,
        timestamp: new Date()
      };

      setMessages(prev => [...prev, botMessage]);
      setIsTyping(false);
    }, 1000 + Math.random() * 1000); // Random delay between 1-2 seconds
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary to-primary-dark">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="bg-primary-dark/20 backdrop-blur-sm rounded-xl p-4 mb-4 text-white max-w-4xl mx-auto">
          <div className="flex items-center gap-3 mb-3">
            <div className="bg-white/20 p-2 rounded-full">
              <Bot size={20} />
            </div>
            <div>
              <h1 className="text-xl font-bold">DONAURA Chatbot</h1>
              <p className="text-primary-100 text-sm">Your intelligent guide to the DONAURA platform</p>
            </div>
            <div className="ml-auto">
              <Sparkles className="text-yellow-300" size={20} />
            </div>
          </div>
          
          {/* Quick suggestions */}
          <div className="flex flex-wrap gap-2">
            {quickSuggestions.map((suggestion, index) => (
              <button
                key={index}
                onClick={() => handleQuickSuggestion(suggestion)}
                className="bg-white/20 hover:bg-white/30 text-white text-xs px-2 py-1 rounded-full transition-colors"
              >
                {suggestion}
              </button>
            ))}
          </div>
        </div>

        {/* Chat Container */}
        <div className="bg-white rounded-2xl shadow-xl overflow-hidden max-w-4xl mx-auto">
          {/* Messages */}
          <div className="h-80 overflow-y-auto p-4 space-y-3 bg-gray-50">
            {messages.map((message) => (
              <div
                key={message.id}
                className={`flex gap-3 ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                {message.type === 'bot' && (
                  <div className="flex-shrink-0">
                    <div className="w-8 h-8 bg-primary rounded-full flex items-center justify-center">
                      <Bot size={16} className="text-white" />
                    </div>
                  </div>
                )}
                
                <div
                  className={`max-w-sm lg:max-w-lg px-3 py-2 rounded-xl ${
                    message.type === 'user'
                      ? 'bg-primary text-white rounded-br-sm'
                      : 'bg-white border border-gray-200 rounded-bl-sm'
                  }`}
                >
                  <div className="text-sm whitespace-pre-wrap">{message.text}</div>
                  <div className={`text-xs mt-1 ${message.type === 'user' ? 'text-primary-100' : 'text-gray-500'}`}>
                    {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </div>
                </div>

                {message.type === 'user' && (
                  <div className="flex-shrink-0">
                    <div className="w-8 h-8 bg-gray-300 rounded-full flex items-center justify-center">
                      <User size={16} className="text-gray-600" />
                    </div>
                  </div>
                )}
              </div>
            ))}

            {isTyping && (
              <div className="flex gap-3 justify-start">
                <div className="flex-shrink-0">
                  <div className="w-8 h-8 bg-primary rounded-full flex items-center justify-center">
                    <Bot size={16} className="text-white" />
                  </div>
                </div>
                <div className="bg-white border border-gray-200 rounded-2xl rounded-bl-sm px-4 py-3">
                  <div className="flex space-x-1">
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                  </div>
                </div>
              </div>
            )}
            
            <div ref={messagesEndRef} />
          </div>

          {/* Input */}
          <div className="p-3 bg-white border-t border-gray-200">
            <div className="flex gap-2">
              <input
                type="text"
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Ask me anything about DONAURA..."
                className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent text-sm"
                disabled={isTyping}
              />
              <button
                onClick={() => handleSendMessage()}
                disabled={!inputMessage.trim() || isTyping}
                className="px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary-dark disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center gap-1 text-sm"
              >
                <Send size={14} />
                Send
              </button>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="text-center mt-4 text-white/80 max-w-4xl mx-auto">
          <p className="text-xs">
            💡 I have complete knowledge about DONAURA and can help with donations, campaigns, accounts, and more!
          </p>
        </div>
      </div>
    </div>
  );
}