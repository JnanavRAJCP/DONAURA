import { useState } from 'react';

const RazorpayPayment = ({ 
  campaignId, 
  campaignTitle, 
  maxAmount,
  initialData,
  onSuccess, 
  onFailure, 
  onOverflow,
  onClose 
}) => {
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    amount: initialData?.amount || '',
    donor_name: initialData?.donor_name || '',
    donor_email: initialData?.donor_email || '',
    donor_phone: initialData?.donor_phone || '',
    message: initialData?.message || '',
    is_anonymous: initialData?.is_anonymous || false,
    share_on_social: initialData?.share_on_social !== undefined ? initialData.share_on_social : true
  });
  const [errors, setErrors] = useState({});

  const validateForm = () => {
    const newErrors = {};
    
    if (!formData.amount || parseFloat(formData.amount) < 1) {
      newErrors.amount = 'Please enter a valid amount (minimum ₹1)';
    } else if (maxAmount && parseFloat(formData.amount) > maxAmount) {
      newErrors.amount = `Amount cannot exceed ₹${maxAmount.toLocaleString()} (remaining needed for this campaign)`;
    }
    
    if (!formData.donor_name.trim()) {
      newErrors.donor_name = 'Please enter your name';
    }
    
    if (!formData.donor_email.trim()) {
      newErrors.donor_email = 'Please enter your email';
    } else if (!/\S+@\S+\.\S+/.test(formData.donor_email)) {
      newErrors.donor_email = 'Please enter a valid email';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    
    // Check for overflow on amount change
    if (name === 'amount' && maxAmount && parseFloat(value) > maxAmount) {
      if (onOverflow) {
        onOverflow(parseFloat(value));
        return;
      }
    }
    
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
    
    // Clear error when user starts typing
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: '' }));
    }
  };

  const loadRazorpayScript = () => {
    return new Promise((resolve) => {
      // In demo mode, we don't need the real Razorpay script
      // Just simulate successful loading
      setTimeout(() => resolve(true), 100);
    });
  };

  const simulateRazorpayCheckout = (options) => {
    return new Promise((resolve, reject) => {
      // Create a modal to simulate Razorpay checkout
      const modal = document.createElement('div');
      modal.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0,0,0,0.8);
        display: flex;
        justify-content: center;
        align-items: center;
        z-index: 10000;
        overflow-y: auto;
      `;

      const content = document.createElement('div');
      content.style.cssText = `
        background: white;
        padding: 30px;
        border-radius: 10px;
        max-width: 450px;
        width: 90%;
        max-height: 90vh;
        overflow-y: auto;
      `;

      content.innerHTML = `
        <div style="text-align: center; margin-bottom: 20px;">
          <h2 style="margin: 0; color: #333; font-size: 24px;">Razorpay</h2>
          <p style="margin: 5px 0; color: #666; font-size: 14px;">Secure Payment Gateway</p>
        </div>
        
        <div style="background: #f8f9fa; padding: 15px; border-radius: 8px; margin-bottom: 20px; text-align: center;">
          <div style="font-size: 18px; font-weight: bold; color: #333;">₹${options.amount / 100}</div>
          <div style="font-size: 12px; color: #666;">Order: ${options.order_id}</div>
        </div>

        <div style="margin-bottom: 20px;">
          <div style="display: flex; border-bottom: 1px solid #ddd; margin-bottom: 15px;">
            <button id="cardTab" style="flex: 1; padding: 10px; border: none; background: #007bff; color: white; cursor: pointer; border-radius: 4px 0 0 0;">💳 Card</button>
            <button id="upiTab" style="flex: 1; padding: 10px; border: none; background: #f8f9fa; color: #666; cursor: pointer;">📱 UPI</button>
            <button id="netbankingTab" style="flex: 1; padding: 10px; border: none; background: #f8f9fa; color: #666; cursor: pointer; border-radius: 0 4px 0 0;">🏦 Banking</button>
          </div>
          
          <div id="cardForm" style="display: block;">
            <div style="margin-bottom: 15px;">
              <label style="display: block; margin-bottom: 5px; font-size: 14px; color: #333;">Card Number</label>
              <input id="cardNumber" type="text" placeholder="1234 5678 9012 3456" maxlength="19" style="width: 100%; padding: 12px; border: 1px solid #ddd; border-radius: 4px; font-size: 16px; box-sizing: border-box;" />
            </div>
            <div style="display: flex; gap: 10px; margin-bottom: 15px;">
              <div style="flex: 1;">
                <label style="display: block; margin-bottom: 5px; font-size: 14px; color: #333;">Expiry</label>
                <input id="cardExpiry" type="text" placeholder="MM/YY" maxlength="5" style="width: 100%; padding: 12px; border: 1px solid #ddd; border-radius: 4px; font-size: 16px; box-sizing: border-box;" />
              </div>
              <div style="flex: 1;">
                <label style="display: block; margin-bottom: 5px; font-size: 14px; color: #333;">CVV</label>
                <input id="cardCvv" type="text" placeholder="123" maxlength="4" style="width: 100%; padding: 12px; border: 1px solid #ddd; border-radius: 4px; font-size: 16px; box-sizing: border-box;" />
              </div>
            </div>
            <div style="margin-bottom: 15px;">
              <label style="display: block; margin-bottom: 5px; font-size: 14px; color: #333;">Cardholder Name</label>
              <input id="cardName" type="text" placeholder="Name on card" style="width: 100%; padding: 12px; border: 1px solid #ddd; border-radius: 4px; font-size: 16px; box-sizing: border-box;" />
            </div>
          </div>
          
          <div id="upiForm" style="display: none;">
            <div style="margin-bottom: 15px;">
              <label style="display: block; margin-bottom: 5px; font-size: 14px; color: #333;">UPI ID</label>
              <input id="upiId" type="text" placeholder="yourname@upi" style="width: 100%; padding: 12px; border: 1px solid #ddd; border-radius: 4px; font-size: 16px; box-sizing: border-box;" />
            </div>
            <div style="text-align: center; margin: 15px 0;">
              <div style="font-size: 14px; color: #666; margin-bottom: 10px;">Or scan QR code</div>
              <div style="width: 150px; height: 150px; background: white; margin: 0 auto; border: 2px solid #ddd; border-radius: 8px; position: relative; overflow: hidden;">
                <svg width="150" height="150" style="display: block;">
                  <!-- QR Code pattern simulation -->
                  <rect x="10" y="10" width="20" height="20" fill="#000"/>
                  <rect x="40" y="10" width="10" height="10" fill="#000"/>
                  <rect x="60" y="10" width="10" height="10" fill="#000"/>
                  <rect x="80" y="10" width="20" height="20" fill="#000"/>
                  <rect x="110" y="10" width="20" height="20" fill="#000"/>
                  
                  <rect x="10" y="40" width="10" height="10" fill="#000"/>
                  <rect x="30" y="40" width="10" height="10" fill="#000"/>
                  <rect x="50" y="40" width="20" height="10" fill="#000"/>
                  <rect x="80" y="40" width="10" height="10" fill="#000"/>
                  <rect x="100" y="40" width="10" height="10" fill="#000"/>
                  <rect x="120" y="40" width="20" height="10" fill="#000"/>
                  
                  <rect x="20" y="60" width="10" height="10" fill="#000"/>
                  <rect x="40" y="60" width="20" height="10" fill="#000"/>
                  <rect x="70" y="60" width="10" height="10" fill="#000"/>
                  <rect x="90" y="60" width="20" height="10" fill="#000"/>
                  <rect x="120" y="60" width="10" height="10" fill="#000"/>
                  
                  <rect x="10" y="80" width="10" height="10" fill="#000"/>
                  <rect x="30" y="80" width="20" height="10" fill="#000"/>
                  <rect x="60" y="80" width="10" height="10" fill="#000"/>
                  <rect x="80" y="80" width="20" height="10" fill="#000"/>
                  <rect x="110" y="80" width="10" height="10" fill="#000"/>
                  <rect x="130" y="80" width="10" height="10" fill="#000"/>
                  
                  <rect x="20" y="100" width="20" height="10" fill="#000"/>
                  <rect x="50" y="100" width="10" height="10" fill="#000"/>
                  <rect x="70" y="100" width="20" height="10" fill="#000"/>
                  <rect x="100" y="100" width="10" height="10" fill="#000"/>
                  <rect x="120" y="100" width="20" height="10" fill="#000"/>
                  
                  <rect x="10" y="120" width="20" height="20" fill="#000"/>
                  <rect x="40" y="120" width="10" height="10" fill="#000"/>
                  <rect x="60" y="120" width="20" height="10" fill="#000"/>
                  <rect x="90" y="120" width="10" height="10" fill="#000"/>
                  <rect x="110" y="120" width="20" height="20" fill="#000"/>
                  
                  <!-- Corner squares -->
                  <rect x="15" y="15" width="10" height="10" fill="#fff"/>
                  <rect x="115" y="15" width="10" height="10" fill="#fff"/>
                  <rect x="15" y="125" width="10" height="10" fill="#fff"/>
                </svg>
                <div style="position: absolute; bottom: 5px; left: 0; right: 0; text-align: center; font-size: 10px; color: #666; background: rgba(255,255,255,0.9); padding: 2px;">
                  UPI QR Code
                </div>
              </div>
              <div style="font-size: 12px; color: #666; margin-top: 8px;">
                Scan with any UPI app
              </div>
            </div>
          </div>
          
          <div id="netbankingForm" style="display: none;">
            <div style="margin-bottom: 15px;">
              <label style="display: block; margin-bottom: 5px; font-size: 14px; color: #333;">Select Bank</label>
              <select id="bankSelect" style="width: 100%; padding: 12px; border: 1px solid #ddd; border-radius: 4px; font-size: 16px; box-sizing: border-box;">
                <option value="">Choose your bank</option>
                <option value="hdfc">HDFC Bank</option>
                <option value="icici">ICICI Bank</option>
                <option value="sbi">State Bank of India</option>
                <option value="axis">Axis Bank</option>
                <option value="kotak">Kotak Mahindra Bank</option>
              </select>
            </div>
          </div>
        </div>

        <div style="margin-bottom: 15px;">
          <div style="background: #e8f5e8; padding: 10px; border-radius: 4px; font-size: 12px; color: #2d5a2d;">
            🔒 Your payment is secured with 256-bit SSL encryption
          </div>
        </div>

        <div style="display: flex; gap: 10px;">
          <button id="payBtn" style="flex: 1; padding: 15px; background: #28a745; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 16px; font-weight: bold;">Pay ₹${options.amount / 100}</button>
          <button id="cancelBtn" style="padding: 15px 20px; background: #6c757d; color: white; border: none; border-radius: 4px; cursor: pointer;">Cancel</button>
        </div>
        
        <div style="text-align: center; margin-top: 15px; font-size: 12px; color: #666;">
          Test Mode - No real money will be charged
        </div>
      `;

      modal.appendChild(content);
      document.body.appendChild(modal);

      let selectedMethod = 'card';

      // Format card number input
      const cardNumberInput = content.querySelector('#cardNumber');
      cardNumberInput.addEventListener('input', (e) => {
        let value = e.target.value.replace(/\s/g, '').replace(/[^0-9]/gi, '');
        let formattedValue = value.match(/.{1,4}/g)?.join(' ') || value;
        e.target.value = formattedValue;
      });

      // Format expiry input
      const cardExpiryInput = content.querySelector('#cardExpiry');
      cardExpiryInput.addEventListener('input', (e) => {
        let value = e.target.value.replace(/\D/g, '');
        if (value.length >= 2) {
          value = value.substring(0, 2) + '/' + value.substring(2, 4);
        }
        e.target.value = value;
      });

      // CVV input - numbers only
      const cardCvvInput = content.querySelector('#cardCvv');
      cardCvvInput.addEventListener('input', (e) => {
        e.target.value = e.target.value.replace(/\D/g, '');
      });

      // Tab switching
      const switchTab = (method) => {
        selectedMethod = method;
        
        // Reset tab styles
        content.querySelector('#cardTab').style.cssText = 'flex: 1; padding: 10px; border: none; background: #f8f9fa; color: #666; cursor: pointer;';
        content.querySelector('#upiTab').style.cssText = 'flex: 1; padding: 10px; border: none; background: #f8f9fa; color: #666; cursor: pointer;';
        content.querySelector('#netbankingTab').style.cssText = 'flex: 1; padding: 10px; border: none; background: #f8f9fa; color: #666; cursor: pointer; border-radius: 0 4px 0 0;';
        
        // Hide all forms
        content.querySelector('#cardForm').style.display = 'none';
        content.querySelector('#upiForm').style.display = 'none';
        content.querySelector('#netbankingForm').style.display = 'none';
        
        // Show selected tab and form
        if (method === 'card') {
          content.querySelector('#cardTab').style.cssText = 'flex: 1; padding: 10px; border: none; background: #007bff; color: white; cursor: pointer; border-radius: 4px 0 0 0;';
          content.querySelector('#cardForm').style.display = 'block';
        } else if (method === 'upi') {
          content.querySelector('#upiTab').style.cssText = 'flex: 1; padding: 10px; border: none; background: #007bff; color: white; cursor: pointer;';
          content.querySelector('#upiForm').style.display = 'block';
        } else if (method === 'netbanking') {
          content.querySelector('#netbankingTab').style.cssText = 'flex: 1; padding: 10px; border: none; background: #007bff; color: white; cursor: pointer; border-radius: 0 4px 0 0;';
          content.querySelector('#netbankingForm').style.display = 'block';
        }
      };

      // Add tab event listeners
      content.querySelector('#cardTab').onclick = () => switchTab('card');
      content.querySelector('#upiTab').onclick = () => switchTab('upi');
      content.querySelector('#netbankingTab').onclick = () => switchTab('netbanking');

      // Validate form based on selected method
      const validateForm = () => {
        if (selectedMethod === 'card') {
          const cardNumber = content.querySelector('#cardNumber').value.replace(/\s/g, '');
          const cardExpiry = content.querySelector('#cardExpiry').value;
          const cardCvv = content.querySelector('#cardCvv').value;
          const cardName = content.querySelector('#cardName').value;
          
          if (!cardNumber || cardNumber.length < 13) {
            alert('Please enter a valid card number');
            return false;
          }
          if (!cardExpiry || cardExpiry.length < 5) {
            alert('Please enter a valid expiry date');
            return false;
          }
          if (!cardCvv || cardCvv.length < 3) {
            alert('Please enter a valid CVV');
            return false;
          }
          if (!cardName.trim()) {
            alert('Please enter cardholder name');
            return false;
          }
        } else if (selectedMethod === 'upi') {
          const upiId = content.querySelector('#upiId').value;
          if (!upiId || !upiId.includes('@')) {
            alert('Please enter a valid UPI ID');
            return false;
          }
        } else if (selectedMethod === 'netbanking') {
          const bank = content.querySelector('#bankSelect').value;
          if (!bank) {
            alert('Please select a bank');
            return false;
          }
        }
        return true;
      };

      content.querySelector('#payBtn').onclick = () => {
        if (!validateForm()) return;
        
        document.body.removeChild(modal);
        
        // Simulate successful payment
        const response = {
          razorpay_order_id: options.order_id,
          razorpay_payment_id: `pay_demo_${Date.now()}`,
          razorpay_signature: `demo_signature_${Math.random().toString(36).substr(2, 9)}`
        };
        
        resolve(response);
      };

      content.querySelector('#cancelBtn').onclick = () => {
        document.body.removeChild(modal);
        reject(new Error('Payment cancelled by user'));
      };
    });
  };

  const handlePayment = async () => {
    if (!validateForm()) return;

    setLoading(true);
    
    try {
      // Load Razorpay script
      const scriptLoaded = await loadRazorpayScript();
      if (!scriptLoaded) {
        throw new Error('Failed to load Razorpay SDK');
      }

      // Create Razorpay order
      const authToken = localStorage.getItem('authToken');
      const headers = {
        'Content-Type': 'application/json',
      };
      
      // Only add auth token if it exists
      if (authToken) {
        headers['X-Auth-Token'] = authToken;
      }
      
      const response = await fetch('http://localhost:8000/api/payment/razorpay/create-order/', {
        method: 'POST',
        headers: headers,
        credentials: 'include',
        body: JSON.stringify({
          campaign_id: campaignId,
          amount: parseFloat(formData.amount),
          donor_name: formData.donor_name,
          donor_email: formData.donor_email,
          donor_phone: formData.donor_phone,
          notes: {
            message: formData.message,
            is_anonymous: formData.is_anonymous,
            share_on_social: formData.share_on_social
          }
        })
      });

      const orderData = await response.json();
      
      if (!orderData.success) {
        throw new Error(orderData.error || 'Failed to create payment order');
      }

      // Configure payment options
      const options = {
        key: orderData.order.key,
        amount: orderData.order.amount,
        currency: orderData.order.currency,
        name: orderData.order.name,
        description: orderData.order.description,
        image: orderData.order.image,
        order_id: orderData.order.id,
        prefill: orderData.order.prefill,
        theme: orderData.order.theme
      };

      try {
        // Use simulated checkout instead of real Razorpay
        const response = await simulateRazorpayCheckout(options);
        
        // Verify payment on backend
        const verifyHeaders = {
          'Content-Type': 'application/json',
        };
        
        // Only add auth token if it exists
        if (authToken) {
          verifyHeaders['X-Auth-Token'] = authToken;
        }
        
        const verifyResponse = await fetch('http://localhost:8000/api/payment/razorpay/verify-payment/', {
          method: 'POST',
          headers: verifyHeaders,
          credentials: 'include',
          body: JSON.stringify({
            razorpay_order_id: response.razorpay_order_id,
            razorpay_payment_id: response.razorpay_payment_id,
            razorpay_signature: response.razorpay_signature
          })
        });

        const verifyData = await verifyResponse.json();
        
        if (verifyData.success) {
          if (onSuccess) {
            onSuccess({
              donation: verifyData.donation,
              receipt: verifyData.receipt,
              message: verifyData.message
            });
          }
        } else {
          throw new Error(verifyData.error || 'Payment verification failed');
        }
      } catch (error) {
        console.error('Payment error:', error);
        if (error.message !== 'Payment cancelled by user') {
          if (onFailure) {
            onFailure(error.message || 'Payment failed');
          }
        }
      } finally {
        setLoading(false);
      }

    } catch (error) {
      console.error('Payment error:', error);
      setLoading(false);
      if (onFailure) {
        onFailure(error.message || 'Payment failed');
      }
    }
  };

  const quickAmounts = [100, 500, 1000, 2500, 5000];

  return (
    <div className="bg-white rounded-lg shadow-lg p-4 sm:p-6 max-w-md mx-auto max-h-[90vh] overflow-y-auto">
      <div className="mb-6">
        <h3 className="text-xl font-bold text-gray-800 mb-2">Make a Donation</h3>
        <p className="text-gray-600 text-sm">
          Support <strong>{campaignTitle}</strong> with your contribution
        </p>
      </div>

      <div className="space-y-4">
        {/* Maximum Amount Info */}
        {maxAmount && maxAmount > 0 && (
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
            <div className="text-sm text-blue-800">
              <strong>Campaign Status:</strong> Only ₹{maxAmount.toLocaleString()} more needed to reach the goal.
            </div>
            <div className="text-xs text-blue-600 mt-1">
              You can donate up to this amount for this campaign.
            </div>
          </div>
        )}

        {/* Quick Amount Selection */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Quick Amount Selection
          </label>
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
            {quickAmounts
              .filter(amount => !maxAmount || amount <= maxAmount)
              .map(amount => (
                <button
                  key={amount}
                  type="button"
                  onClick={() => setFormData(prev => ({ ...prev, amount: amount.toString() }))}
                  className={`px-3 py-2 text-sm border rounded-lg transition-colors ${
                    formData.amount === amount.toString()
                      ? 'bg-blue-500 text-white border-blue-500'
                      : 'bg-gray-50 text-gray-700 border-gray-300 hover:bg-gray-100'
                  }`}
                >
                  ₹{amount}
                </button>
              ))}
            {maxAmount && maxAmount > 0 && maxAmount < Math.max(...quickAmounts) && (
              <button
                type="button"
                onClick={() => setFormData(prev => ({ ...prev, amount: maxAmount.toString() }))}
                className={`px-3 py-2 text-sm border rounded-lg transition-colors ${
                  formData.amount === maxAmount.toString()
                    ? 'bg-green-500 text-white border-green-500'
                    : 'bg-green-50 text-green-700 border-green-300 hover:bg-green-100'
                }`}
              >
                ₹{maxAmount.toLocaleString()} (Max)
              </button>
            )}
          </div>
        </div>

        {/* Custom Amount */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Amount (₹) *
          </label>
          <input
            type="number"
            name="amount"
            value={formData.amount}
            onChange={handleInputChange}
            className={`w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 ${
              errors.amount ? 'border-red-500' : 'border-gray-300'
            }`}
            placeholder="Enter amount"
            min="1"
            max={maxAmount || undefined}
          />
          {errors.amount && (
            <p className="text-red-500 text-xs mt-1">{errors.amount}</p>
          )}
        </div>

        {/* Donor Name */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Your Name *
          </label>
          <input
            type="text"
            name="donor_name"
            value={formData.donor_name}
            onChange={handleInputChange}
            className={`w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 ${
              errors.donor_name ? 'border-red-500' : 'border-gray-300'
            }`}
            placeholder="Enter your name"
          />
          {errors.donor_name && (
            <p className="text-red-500 text-xs mt-1">{errors.donor_name}</p>
          )}
        </div>

        {/* Email */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Email Address *
          </label>
          <input
            type="email"
            name="donor_email"
            value={formData.donor_email}
            onChange={handleInputChange}
            className={`w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 ${
              errors.donor_email ? 'border-red-500' : 'border-gray-300'
            }`}
            placeholder="Enter your email"
          />
          {errors.donor_email && (
            <p className="text-red-500 text-xs mt-1">{errors.donor_email}</p>
          )}
        </div>

        {/* Phone (Optional) */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Phone Number (Optional)
          </label>
          <input
            type="tel"
            name="donor_phone"
            value={formData.donor_phone}
            onChange={handleInputChange}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="Enter your phone number"
          />
        </div>

        {/* Message (Optional) */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Message (Optional)
          </label>
          <textarea
            name="message"
            value={formData.message}
            onChange={handleInputChange}
            rows="2"
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="Leave a message of support..."
          />
        </div>

        {/* Anonymous Donation */}
        <div className="flex items-center">
          <input
            type="checkbox"
            name="is_anonymous"
            checked={formData.is_anonymous}
            onChange={handleInputChange}
            className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
          />
          <label className="ml-2 block text-sm text-gray-700">
            Make this donation anonymous
          </label>
        </div>

        {/* Share on Social Feed */}
        <div className="flex items-center">
          <input
            type="checkbox"
            name="share_on_social"
            checked={formData.share_on_social}
            onChange={handleInputChange}
            className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
          />
          <label className="ml-2 block text-sm text-gray-700">
            📢 Share my donation on social feed (inspire others!)
          </label>
        </div>
        
        {formData.share_on_social && !formData.is_anonymous && (
          <div className="text-xs text-gray-600 bg-blue-50 p-2 rounded">
            💡 Your donation will be shared on the social feed to inspire others to contribute!
          </div>
        )}
        
        {formData.is_anonymous && formData.share_on_social && (
          <div className="text-xs text-gray-600 bg-yellow-50 p-2 rounded">
            ℹ️ Your donation will be shared anonymously on the social feed.
          </div>
        )}

        {/* Payment Button */}
        <button
          onClick={handlePayment}
          disabled={loading}
          className={`w-full py-3 px-4 rounded-lg font-medium transition-colors ${
            loading
              ? 'bg-gray-400 cursor-not-allowed'
              : 'bg-blue-600 hover:bg-blue-700 text-white'
          }`}
        >
          {loading ? (
            <div className="flex items-center justify-center">
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
              Processing...
            </div>
          ) : (
            `Donate ₹${formData.amount || '0'} Securely`
          )}
        </button>

        {/* Security Info */}
        <div className="text-center text-xs text-gray-500 mt-4">
          <p>🔒 Secured by Razorpay • Test Mode</p>
          <p>No real money will be charged</p>
        </div>
      </div>
    </div>
  );
};

export default RazorpayPayment;