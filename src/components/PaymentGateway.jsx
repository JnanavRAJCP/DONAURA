import { useState, useEffect } from 'react';
import { CreditCard, Smartphone, Building2, Wallet, ArrowLeft, CheckCircle, XCircle, Clock, AlertCircle } from 'lucide-react';

export default function PaymentGateway({ campaignId, amount, onSuccess, onCancel }) {
  const [step, setStep] = useState('details'); // details, payment, processing, result
  const [paymentMethod, setPaymentMethod] = useState('card');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [order, setOrder] = useState(null);
  const [paymentResult, setPaymentResult] = useState(null);
  
  // Form data
  const [donorDetails, setDonorDetails] = useState({
    name: '',
    email: '',
    phone: ''
  });
  
  const [paymentDetails, setPaymentDetails] = useState({
    // Card details
    cardNumber: '',
    cardExpiry: '',
    cardCvv: '',
    cardHolderName: '',
    
    // Net banking
    bankCode: '',
    
    // UPI
    upiId: '',
    
    // Wallet
    walletType: ''
  });

  const paymentMethods = [
    { code: 'card', name: 'Credit/Debit Card', icon: CreditCard, color: 'bg-blue-500' },
    { code: 'netbanking', name: 'Net Banking', icon: Building2, color: 'bg-green-500' },
    { code: 'upi', name: 'UPI', icon: Smartphone, color: 'bg-purple-500' },
    { code: 'wallet', name: 'Digital Wallet', icon: Wallet, color: 'bg-orange-500' }
  ];

  const banks = [
    { code: 'HDFC', name: 'HDFC Bank' },
    { code: 'ICICI', name: 'ICICI Bank' },
    { code: 'SBI', name: 'State Bank of India' },
    { code: 'AXIS', name: 'Axis Bank' },
    { code: 'KOTAK', name: 'Kotak Mahindra Bank' },
    { code: 'YES', name: 'Yes Bank' }
  ];

  const wallets = [
    { code: 'paytm', name: 'Paytm' },
    { code: 'phonepe', name: 'PhonePe' },
    { code: 'googlepay', name: 'Google Pay' },
    { code: 'amazonpay', name: 'Amazon Pay' }
  ];

  const handleDonorDetailsSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      // Create payment order
      const response = await fetch('/api/payment/orders/create/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('authToken')}`
        },
        credentials: 'include',
        body: JSON.stringify({
          campaign_id: campaignId,
          amount: amount,
          donor_name: donorDetails.name,
          donor_email: donorDetails.email,
          donor_phone: donorDetails.phone
        })
      });

      const data = await response.json();

      if (data.success) {
        setOrder(data.order);
        setStep('payment');
      } else {
        setError(data.error || 'Failed to create payment order');
      }
    } catch (error) {
      setError('Network error. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handlePaymentSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setStep('processing');

    try {
      // Prepare payment data
      const paymentData = {
        order_id: order.order_id,
        payment_method: paymentMethod,
        ...paymentDetails
      };

      // Initiate payment
      const response = await fetch('/api/payment/initiate/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('authToken')}`
        },
        credentials: 'include',
        body: JSON.stringify(paymentData)
      });

      const data = await response.json();

      if (data.success) {
        // Simulate processing time
        setTimeout(() => {
          setPaymentResult(data.payment_result);
          setStep('result');
          
          // If successful, call onSuccess after a delay
          if (data.payment_result.status === 'success') {
            setTimeout(() => {
              onSuccess && onSuccess({
                orderId: order.order_id,
                amount: order.amount,
                transactionId: data.transaction.transaction_id
              });
            }, 2000);
          }
        }, 3000);
      } else {
        setError(data.error || 'Payment initiation failed');
        setStep('payment');
      }
    } catch (error) {
      setError('Network error. Please try again.');
      setStep('payment');
    } finally {
      setLoading(false);
    }
  };

  const renderDonorDetailsForm = () => (
    <div className="space-y-6">
      <div className="text-center">
        <h2 className="text-2xl font-bold text-gray-900">Donation Details</h2>
        <p className="text-gray-600 mt-2">Please provide your details for the donation receipt</p>
      </div>

      <div className="bg-blue-50 p-4 rounded-lg">
        <div className="flex justify-between items-center">
          <span className="text-gray-700">Donation Amount:</span>
          <span className="text-2xl font-bold text-blue-600">₹{amount.toLocaleString()}</span>
        </div>
      </div>

      <form onSubmit={handleDonorDetailsSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Full Name *
          </label>
          <input
            type="text"
            required
            value={donorDetails.name}
            onChange={(e) => setDonorDetails({...donorDetails, name: e.target.value})}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="Enter your full name"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Email Address *
          </label>
          <input
            type="email"
            required
            value={donorDetails.email}
            onChange={(e) => setDonorDetails({...donorDetails, email: e.target.value})}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="Enter your email address"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Phone Number
          </label>
          <input
            type="tel"
            value={donorDetails.phone}
            onChange={(e) => setDonorDetails({...donorDetails, phone: e.target.value})}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="Enter your phone number"
          />
        </div>

        {error && (
          <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-red-600 text-sm">
            {error}
          </div>
        )}

        <div className="flex gap-3">
          <button
            type="button"
            onClick={onCancel}
            className="flex-1 px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50"
          >
            Cancel
          </button>
          <button
            type="submit"
            disabled={loading}
            className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
          >
            {loading ? 'Creating Order...' : 'Continue to Payment'}
          </button>
        </div>
      </form>
    </div>
  );

  const renderPaymentMethodForm = () => (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <button
          onClick={() => setStep('details')}
          className="p-2 hover:bg-gray-100 rounded-lg"
        >
          <ArrowLeft size={20} />
        </button>
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Choose Payment Method</h2>
          <p className="text-gray-600">Order ID: {order?.order_id}</p>
        </div>
      </div>

      <div className="bg-green-50 p-4 rounded-lg">
        <div className="flex justify-between items-center">
          <span className="text-gray-700">Amount to Pay:</span>
          <span className="text-2xl font-bold text-green-600">₹{order?.amount}</span>
        </div>
      </div>

      {/* Payment Method Selection */}
      <div className="grid grid-cols-2 gap-3">
        {paymentMethods.map((method) => {
          const Icon = method.icon;
          return (
            <button
              key={method.code}
              onClick={() => setPaymentMethod(method.code)}
              className={`p-4 border-2 rounded-lg flex flex-col items-center gap-2 transition-colors ${
                paymentMethod === method.code
                  ? 'border-blue-500 bg-blue-50'
                  : 'border-gray-200 hover:border-gray-300'
              }`}
            >
              <div className={`p-2 rounded-lg text-white ${method.color}`}>
                <Icon size={24} />
              </div>
              <span className="text-sm font-medium">{method.name}</span>
            </button>
          );
        })}
      </div>

      {/* Payment Method Details */}
      <form onSubmit={handlePaymentSubmit} className="space-y-4">
        {paymentMethod === 'card' && (
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Card Number *
              </label>
              <input
                type="text"
                required
                maxLength="19"
                value={paymentDetails.cardNumber}
                onChange={(e) => {
                  let value = e.target.value.replace(/\s/g, '').replace(/[^0-9]/gi, '');
                  let formattedValue = value.match(/.{1,4}/g)?.join(' ') || value;
                  setPaymentDetails({...paymentDetails, cardNumber: formattedValue});
                }}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="1234 5678 9012 3456"
              />
            </div>
            
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Expiry Date *
                </label>
                <input
                  type="text"
                  required
                  maxLength="5"
                  value={paymentDetails.cardExpiry}
                  onChange={(e) => {
                    let value = e.target.value.replace(/\D/g, '');
                    if (value.length >= 2) {
                      value = value.substring(0, 2) + '/' + value.substring(2, 4);
                    }
                    setPaymentDetails({...paymentDetails, cardExpiry: value});
                  }}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="MM/YY"
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  CVV *
                </label>
                <input
                  type="text"
                  required
                  maxLength="4"
                  value={paymentDetails.cardCvv}
                  onChange={(e) => setPaymentDetails({...paymentDetails, cardCvv: e.target.value.replace(/\D/g, '')})}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="123"
                />
              </div>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Cardholder Name *
              </label>
              <input
                type="text"
                required
                value={paymentDetails.cardHolderName}
                onChange={(e) => setPaymentDetails({...paymentDetails, cardHolderName: e.target.value})}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Name as on card"
              />
            </div>
          </div>
        )}

        {paymentMethod === 'netbanking' && (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Select Your Bank *
            </label>
            <select
              required
              value={paymentDetails.bankCode}
              onChange={(e) => setPaymentDetails({...paymentDetails, bankCode: e.target.value})}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="">Choose your bank</option>
              {banks.map((bank) => (
                <option key={bank.code} value={bank.code}>
                  {bank.name}
                </option>
              ))}
            </select>
          </div>
        )}

        {paymentMethod === 'upi' && (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              UPI ID *
            </label>
            <input
              type="text"
              required
              value={paymentDetails.upiId}
              onChange={(e) => setPaymentDetails({...paymentDetails, upiId: e.target.value})}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="yourname@upi"
            />
          </div>
        )}

        {paymentMethod === 'wallet' && (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Select Wallet *
            </label>
            <select
              required
              value={paymentDetails.walletType}
              onChange={(e) => setPaymentDetails({...paymentDetails, walletType: e.target.value})}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="">Choose your wallet</option>
              {wallets.map((wallet) => (
                <option key={wallet.code} value={wallet.code}>
                  {wallet.name}
                </option>
              ))}
            </select>
          </div>
        )}

        {error && (
          <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-red-600 text-sm">
            {error}
          </div>
        )}

        <button
          type="submit"
          disabled={loading}
          className="w-full px-4 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 font-medium"
        >
          {loading ? 'Processing...' : `Pay ₹${order?.amount}`}
        </button>
      </form>
    </div>
  );

  const renderProcessing = () => (
    <div className="text-center space-y-6">
      <div className="animate-spin mx-auto w-16 h-16 border-4 border-blue-500 border-t-transparent rounded-full"></div>
      <div>
        <h2 className="text-2xl font-bold text-gray-900">Processing Payment</h2>
        <p className="text-gray-600 mt-2">Please wait while we process your payment...</p>
        <p className="text-sm text-gray-500 mt-1">This may take a few seconds</p>
      </div>
    </div>
  );

  const renderResult = () => {
    const isSuccess = paymentResult?.status === 'success';
    const isPending = paymentResult?.status === 'pending';
    const isFailed = paymentResult?.status === 'failed';

    return (
      <div className="text-center space-y-6">
        <div className="mx-auto w-16 h-16 flex items-center justify-center rounded-full">
          {isSuccess && <CheckCircle size={64} className="text-green-500" />}
          {isPending && <Clock size={64} className="text-yellow-500" />}
          {isFailed && <XCircle size={64} className="text-red-500" />}
        </div>

        <div>
          <h2 className="text-2xl font-bold text-gray-900">
            {isSuccess && 'Payment Successful!'}
            {isPending && 'Payment Pending'}
            {isFailed && 'Payment Failed'}
          </h2>
          
          <p className="text-gray-600 mt-2">
            {isSuccess && 'Thank you for your generous donation!'}
            {isPending && 'Your payment is being processed. You will receive a confirmation shortly.'}
            {isFailed && 'We encountered an issue processing your payment.'}
          </p>
        </div>

        {order && (
          <div className="bg-gray-50 p-4 rounded-lg text-left">
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-600">Order ID:</span>
                <span className="font-mono">{order.order_id}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Amount:</span>
                <span className="font-semibold">₹{order.amount}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Status:</span>
                <span className={`font-semibold ${
                  isSuccess ? 'text-green-600' : 
                  isPending ? 'text-yellow-600' : 'text-red-600'
                }`}>
                  {paymentResult?.status?.toUpperCase()}
                </span>
              </div>
            </div>
          </div>
        )}

        <div className="space-y-3">
          {isSuccess && (
            <button
              onClick={() => onSuccess && onSuccess({
                orderId: order.order_id,
                amount: order.amount,
                status: 'success'
              })}
              className="w-full px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700"
            >
              Continue
            </button>
          )}
          
          {isFailed && (
            <button
              onClick={() => setStep('payment')}
              className="w-full px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              Try Again
            </button>
          )}
          
          <button
            onClick={onCancel}
            className="w-full px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50"
          >
            Close
          </button>
        </div>
      </div>
    );
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-xl max-w-md w-full max-h-[90vh] overflow-y-auto">
        <div className="p-6">
          {step === 'details' && renderDonorDetailsForm()}
          {step === 'payment' && renderPaymentMethodForm()}
          {step === 'processing' && renderProcessing()}
          {step === 'result' && renderResult()}
        </div>
      </div>
    </div>
  );
}