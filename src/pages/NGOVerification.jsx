import { useState, useEffect } from 'react';
import { CheckCircle, XCircle, Clock, FileText, RefreshCw, Star, AlertTriangle, Globe, Calendar, User, Phone, Mail } from 'lucide-react';

export default function NGOVerification() {
  const [pendingNGOs, setPendingNGOs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [verificationStats, setVerificationStats] = useState({
    pending: 0,
    approved_today: 0,
    avg_processing_time: '2.3 days',
    success_rate: '87%'
  });
  const [selectedNGO, setSelectedNGO] = useState(null);
  const [verificationNotes, setVerificationNotes] = useState('');
  const [showNotesModal, setShowNotesModal] = useState(false);
  const [showDocumentModal, setShowDocumentModal] = useState(false);
  const [selectedDocument, setSelectedDocument] = useState(null);

  useEffect(() => {
    fetchPendingNGOs();
    fetchVerificationStats();
  }, []);

  // Calculate NGO credibility score
  const calculateNGOScore = (ngo) => {
    let score = 0;
    if (ngo.registration_number) score += 25;
    if (ngo.website_url) score += 20;
    if (ngo.phone_number) score += 15;
    if (ngo.organization_name && ngo.organization_name.length > 5) score += 15;
    
    // Check document count - use document_count if available, otherwise parse verification_documents
    let docCount = ngo.document_count || 0;
    if (!docCount && ngo.verification_documents) {
      try {
        if (typeof ngo.verification_documents === 'string') {
          const docs = JSON.parse(ngo.verification_documents);
          docCount = Array.isArray(docs) ? docs.length : 0;
        } else if (Array.isArray(ngo.verification_documents)) {
          docCount = ngo.verification_documents.length;
        }
      } catch (error) {
        console.error('Error calculating document score:', error);
      }
    }
    
    if (docCount >= 3) score += 25;
    
    return score;
  };

  // Get status badge configuration
  const getStatusBadge = (status, score = 0) => {
    const badges = {
      pending: { 
        color: score >= 70 ? 'bg-green-100 text-green-800' : score >= 50 ? 'bg-yellow-100 text-yellow-800' : 'bg-red-100 text-red-800', 
        icon: score >= 70 ? '✅' : score >= 50 ? '⏳' : '🚩', 
        text: score >= 70 ? 'Ready for Approval' : score >= 50 ? 'Under Review' : 'Needs Attention'
      },
      active: { color: 'bg-green-100 text-green-800', icon: '✅', text: 'Verified' },
      rejected: { color: 'bg-red-100 text-red-800', icon: '❌', text: 'Rejected' },
      suspended: { color: 'bg-gray-100 text-gray-800', icon: '⏸️', text: 'Suspended' }
    };
    return badges[status] || badges.pending;
  };

  const fetchVerificationStats = async () => {
    try {
      const authToken = localStorage.getItem('authToken');
      const headers = { 'Content-Type': 'application/json' };
      if (authToken) headers['X-Auth-Token'] = authToken;

      const response = await fetch('http://localhost:8000/api/admin/verification-stats/', {
        method: 'GET',
        headers: headers,
        credentials: 'include',
      });

      if (response.ok) {
        const data = await response.json();
        if (data.success) {
          setVerificationStats(data.stats);
        }
      }
    } catch (error) {
      console.error('Error fetching verification stats:', error);
    }
  };

  const fetchPendingNGOs = async () => {
    setLoading(true);
    setError('');
    try {
      // Add auth token to headers if available
      const authToken = localStorage.getItem('authToken');
      const headers = {
        'Content-Type': 'application/json',
      };
      if (authToken) {
        headers['X-Auth-Token'] = authToken;
      }

      const response = await fetch('http://localhost:8000/api/admin/pending-ngos/', {
        method: 'GET',
        headers: headers,
        credentials: 'include',
      });

      if (response.ok) {
        const data = await response.json();
        if (data.success) {
          setPendingNGOs(data.pending_ngos || []);
          console.log('Fetched pending NGOs:', data.pending_ngos);
        } else {
          setError(data.message || 'Failed to fetch pending NGOs');
          setPendingNGOs([]);
        }
      } else if (response.status === 401) {
        setError('Authentication required. Please login as admin.');
        setPendingNGOs([]);
      } else if (response.status === 403) {
        setError('Admin access required. You do not have permission to view this page.');
        setPendingNGOs([]);
      } else {
        setError(`Server error: ${response.status}`);
        setPendingNGOs([]);
      }
    } catch (error) {
      console.error('Error fetching pending NGOs:', error);
      setError('Network error. Please check if the backend is running.');
      setPendingNGOs([]);
    } finally {
      setLoading(false);
    }
  };

  // Helper function to get CSRF token from cookies
  const getCookie = (name) => {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
      const cookies = document.cookie.split(';');
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim();
        if (cookie.substring(0, name.length + 1) === (name + '=')) {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
          break;
        }
      }
    }
    return cookieValue;
  };

  const handleVerification = async (ngoId, action, notes = '') => {
    try {
      // Check authentication
      const authCheckResponse = await fetch('http://localhost:8000/api/auth/status/', {
        method: 'GET',
        credentials: 'include'
      });
      
      if (!authCheckResponse.ok) {
        alert('Authentication failed. Please login again.');
        return;
      }
      
      const authData = await authCheckResponse.json();
      if (!authData.authenticated || authData.user.role !== 'Admin') {
        alert('Admin access required. Please login as admin.');
        return;
      }
      
      // Prepare headers (no CSRF token needed as backend is @csrf_exempt)
      const authToken = localStorage.getItem('authToken');
      const headers = { 
        'Content-Type': 'application/json'
      };
      
      if (authToken) {
        headers['X-Auth-Token'] = authToken;
      }

      const response = await fetch(`http://localhost:8000/api/admin/verify-ngo-simple/${ngoId}/`, {
        method: 'POST',
        headers: headers,
        credentials: 'include',
        body: JSON.stringify({ 
          action, 
          notes: notes || verificationNotes,
          verification_score: calculateNGOScore(pendingNGOs.find(ngo => ngo.id === ngoId))
        }),
      });

      if (response.ok) {
        const data = await response.json();
        if (data.success) {
          setPendingNGOs(prev => prev.filter(ngo => ngo.id !== ngoId));
          setShowNotesModal(false);
          setVerificationNotes('');
          setSelectedNGO(null);
          
          // Refresh stats
          fetchVerificationStats();
          
          alert(`NGO ${action === 'approve' ? 'approved' : 'rejected'} successfully!`);
        } else {
          alert(`Error: ${data.message}`);
        }
      } else if (response.status === 401) {
        alert('Authentication required. Please login as admin.');
      } else if (response.status === 403) {
        alert('Admin access required.');
      } else {
        alert('Error processing verification. Please try again.');
      }
    } catch (error) {
      console.error('Error processing verification:', error);
      alert('Error processing verification. Please try again.');
    }
  };

  const openNotesModal = (ngo, action) => {
    setSelectedNGO({ ...ngo, action });
    setVerificationNotes('');
    setShowNotesModal(true);
  };

  const handleViewDocument = async (ngoId, documentName) => {
    try {
      const authToken = localStorage.getItem('authToken');
      const headers = { 'Content-Type': 'application/json' };
      if (authToken) headers['X-Auth-Token'] = authToken;

      // Fetch document info from backend
      const response = await fetch(`http://localhost:8000/api/admin/documents/${ngoId}/${documentName}/`, {
        headers: headers,
        credentials: 'include',
      });
      
      if (response.ok) {
        const data = await response.json();
        if (data.success) {
          setSelectedDocument({
            ngoId,
            name: documentName,
            previewUrl: data.document.file_url || null,
            type: data.document.type || 'pdf',
            hasActualFile: data.document.has_actual_file || false,
            fileSize: data.document.size || data.document.file_size || 0,
            uploadedAt: data.document.uploaded_at || null,
            previewText: data.document.preview_text || null
          });
          setShowDocumentModal(true);
        } else {
          alert(`Error: ${data.error || 'Failed to load document'}`);
        }
      } else {
        const errorData = await response.json().catch(() => ({ error: 'Unknown error' }));
        alert(`Error viewing document: ${errorData.error || errorData.message || 'Please try again'}`);
      }
      
    } catch (error) {
      console.error('Error viewing document:', error);
      alert('Error viewing document. Please try again.');
    }
  };

  const handleDownloadDocument = async (ngoId, documentName) => {
    try {
      const authToken = localStorage.getItem('authToken');
      const headers = {};
      if (authToken) headers['X-Auth-Token'] = authToken;

      // Call the backend API to download the document
      const response = await fetch(`http://localhost:8000/api/admin/documents/${ngoId}/${documentName}/download/`, {
        headers: headers,
        credentials: 'include',
      });
      
      if (response.ok) {
        // For demo, this will download a text file
        // In production, this would be the actual PDF
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = documentName;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
      } else {
        const errorData = await response.json();
        alert(`Error downloading document: ${errorData.message}`);
      }
      
    } catch (error) {
      console.error('Error downloading document:', error);
      alert('Error downloading document. Please try again.');
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-64">
        <div className="text-gray-500">Loading pending verifications...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header with Stats */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">NGO Verification Center</h1>
          <p className="text-gray-600">Advanced verification system with smart scoring</p>
        </div>
        <button
          onClick={() => { fetchPendingNGOs(); fetchVerificationStats(); }}
          className="flex items-center gap-2 bg-primary text-white px-4 py-2 rounded-lg hover:bg-primary/90 transition-colors"
          disabled={loading}
        >
          <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
          Refresh
        </button>
      </div>

      {/* Verification Statistics Dashboard */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
          <div className="flex items-center gap-3">
            <Clock className="text-yellow-600" size={24} />
            <div>
              <p className="text-2xl font-bold text-yellow-800">{verificationStats.pending}</p>
              <p className="text-sm text-yellow-600">Pending Review</p>
            </div>
          </div>
        </div>
        
        <div className="bg-green-50 border border-green-200 rounded-lg p-4">
          <div className="flex items-center gap-3">
            <CheckCircle className="text-green-600" size={24} />
            <div>
              <p className="text-2xl font-bold text-green-800">{verificationStats.approved_today}</p>
              <p className="text-sm text-green-600">Approved Today</p>
            </div>
          </div>
        </div>
        
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <div className="flex items-center gap-3">
            <Calendar className="text-blue-600" size={24} />
            <div>
              <p className="text-2xl font-bold text-blue-800">{verificationStats.avg_processing_time}</p>
              <p className="text-sm text-blue-600">Avg Processing</p>
            </div>
          </div>
        </div>
        
        <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
          <div className="flex items-center gap-3">
            <Star className="text-purple-600" size={24} />
            <div>
              <p className="text-2xl font-bold text-purple-800">{verificationStats.success_rate}</p>
              <p className="text-sm text-purple-600">Success Rate</p>
            </div>
          </div>
        </div>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <div className="flex items-center gap-3">
            <AlertTriangle className="text-red-600" size={20} />
            <div>
              <p className="text-red-800 font-medium">Error: {error}</p>
              <button 
                onClick={fetchPendingNGOs}
                className="mt-2 text-sm text-red-700 underline hover:no-underline"
              >
                Try again
              </button>
            </div>
          </div>
        </div>
      )}

      {!error && pendingNGOs.length === 0 ? (
        <div className="bg-white rounded-lg border p-8 text-center">
          <CheckCircle size={48} className="mx-auto text-green-500 mb-4" />
          <h3 className="text-lg font-semibold mb-2">All Caught Up!</h3>
          <p className="text-gray-600">No NGO verification requests pending at the moment.</p>
        </div>
      ) : !error && (
        <div className="space-y-6">
          {pendingNGOs.map((ngo) => {
            const score = calculateNGOScore(ngo);
            const badge = getStatusBadge(ngo.status, score);
            
            // Safely parse documents with error handling
            let documents = [];
            try {
              if (ngo.verification_documents) {
                if (typeof ngo.verification_documents === 'string') {
                  documents = JSON.parse(ngo.verification_documents);
                } else if (Array.isArray(ngo.verification_documents)) {
                  documents = ngo.verification_documents;
                }
              }
            } catch (error) {
              console.error('Error parsing verification documents:', error);
              documents = [];
            }
            
            return (
              <div key={ngo.id} className="bg-white rounded-lg border shadow-sm overflow-hidden">
                {/* NGO Header with Score */}
                <div className="bg-gray-50 px-6 py-4 border-b">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-4">
                      <div className="w-16 h-16 bg-primary/10 rounded-full flex items-center justify-center">
                        <span className="text-primary font-bold text-xl">
                          {ngo.organization_name?.charAt(0) || 'N'}
                        </span>
                      </div>
                      <div>
                        <h3 className="text-xl font-semibold text-gray-900">{ngo.organization_name}</h3>
                        <p className="text-gray-600">Reg. No: {ngo.registration_number}</p>
                        {ngo.website_url && (
                          <div className="flex items-center gap-1 mt-1">
                            <Globe size={14} className="text-gray-500" />
                            <a href={ngo.website_url} target="_blank" rel="noopener noreferrer" 
                               className="text-blue-600 hover:underline text-sm">
                              {ngo.website_url}
                            </a>
                          </div>
                        )}
                      </div>
                    </div>
                    
                    <div className="text-right">
                      <div className="flex items-center gap-2 mb-2">
                        <span className="text-sm font-medium">Credibility Score:</span>
                        <div className="flex items-center gap-1">
                          <div className="w-16 bg-gray-200 rounded-full h-2">
                            <div 
                              className={`h-2 rounded-full ${score >= 70 ? 'bg-green-500' : score >= 50 ? 'bg-yellow-500' : 'bg-red-500'}`}
                              style={{ width: `${score}%` }}
                            ></div>
                          </div>
                          <span className="text-sm font-bold">{score}/100</span>
                        </div>
                      </div>
                      <span className={`inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-medium ${badge.color}`}>
                        <span>{badge.icon}</span>
                        {badge.text}
                      </span>
                    </div>
                  </div>
                </div>

                {/* NGO Details */}
                <div className="p-6">
                  <div className="grid md:grid-cols-3 gap-6 mb-6">
                    {/* Contact Information */}
                    <div>
                      <h4 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
                        <User size={16} />
                        Contact Information
                      </h4>
                      <div className="space-y-2 text-sm">
                        <div className="flex items-center gap-2">
                          <User size={14} className="text-gray-500" />
                          <span>{ngo.user.first_name} {ngo.user.last_name}</span>
                        </div>
                        <div className="flex items-center gap-2">
                          <Mail size={14} className="text-gray-500" />
                          <span>{ngo.user.email}</span>
                        </div>
                        <div className="flex items-center gap-2">
                          <Phone size={14} className="text-gray-500" />
                          <span>{ngo.phone_number || 'Not provided'}</span>
                        </div>
                      </div>
                    </div>

                    {/* Application Details */}
                    <div>
                      <h4 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
                        <Calendar size={16} />
                        Application Details
                      </h4>
                      <div className="space-y-2 text-sm">
                        <p><strong>Applied:</strong> {new Date(ngo.created_at).toLocaleDateString()}</p>
                        <p><strong>Username:</strong> {ngo.user.username}</p>
                        <p><strong>Documents:</strong> {ngo.document_count || documents.length} files uploaded</p>
                        <p><strong>Status:</strong> {ngo.status}</p>
                      </div>
                    </div>

                    {/* Verification Checklist */}
                    <div>
                      <h4 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
                        <CheckCircle size={16} />
                        Verification Checklist
                      </h4>
                      <div className="space-y-2 text-sm">
                        <div className={`flex items-center gap-2 ${ngo.organization_name ? 'text-green-600' : 'text-red-600'}`}>
                          {ngo.organization_name ? '✅' : '❌'} Organization Name
                        </div>
                        <div className={`flex items-center gap-2 ${ngo.registration_number ? 'text-green-600' : 'text-red-600'}`}>
                          {ngo.registration_number ? '✅' : '❌'} Registration Number
                        </div>
                        <div className={`flex items-center gap-2 ${(ngo.document_count || documents.length) >= 3 ? 'text-green-600' : 'text-yellow-600'}`}>
                          {(ngo.document_count || documents.length) >= 3 ? '✅' : '⚠️'} Documents ({ngo.document_count || documents.length}/3+)
                        </div>
                        <div className={`flex items-center gap-2 ${ngo.phone_number ? 'text-green-600' : 'text-yellow-600'}`}>
                          {ngo.phone_number ? '✅' : '⚠️'} Phone Number
                        </div>
                        <div className={`flex items-center gap-2 ${ngo.website_url ? 'text-green-600' : 'text-gray-500'}`}>
                          {ngo.website_url ? '✅' : '➖'} Website (Optional)
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Documents Section */}
                  {(ngo.document_count > 0 || documents.length > 0) && (
                    <div className="mb-6">
                      <h4 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
                        <FileText size={16} />
                        Submitted Documents ({ngo.document_count || documents.length})
                      </h4>
                      <div className="space-y-2">
                        {documents.map((doc, index) => (
                          <div key={doc.id || index} className="flex items-center justify-between bg-white border border-gray-200 px-4 py-3 rounded-lg">
                            <div className="flex items-center gap-3">
                              <FileText size={16} className="text-gray-600" />
                              <div>
                                <p className="font-medium text-gray-900">{doc.name || doc}</p>
                                <p className="text-xs text-gray-500">
                                  {doc.size ? `${(doc.size / 1024).toFixed(2)} KB` : 'PDF Document'}
                                  {doc.uploaded_at && ` • Uploaded ${new Date(doc.uploaded_at).toLocaleDateString()}`}
                                </p>
                              </div>
                            </div>
                            <div className="flex gap-2">
                              <button
                                onClick={() => handleViewDocument(ngo.id, doc.name || doc)}
                                className="flex items-center gap-1 px-3 py-1 bg-blue-100 text-blue-700 rounded-md hover:bg-blue-200 transition-colors text-sm"
                              >
                                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                                </svg>
                                View
                              </button>
                              <button
                                onClick={() => handleDownloadDocument(ngo.id, doc)}
                                className="flex items-center gap-1 px-3 py-1 bg-green-100 text-green-700 rounded-md hover:bg-green-200 transition-colors text-sm"
                              >
                                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                                </svg>
                                Download
                              </button>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Action Buttons */}
                  <div className="flex items-center justify-between pt-4 border-t">
                    <div className="text-sm text-gray-600">
                      Score: {score}/100 • Applied {Math.ceil((new Date() - new Date(ngo.created_at)) / (1000 * 60 * 60 * 24))} days ago
                    </div>
                    
                    <div className="flex gap-3">
                      <button
                        onClick={() => openNotesModal(ngo, 'reject')}
                        className="flex items-center gap-2 bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors"
                      >
                        <XCircle size={16} />
                        Reject with Notes
                      </button>
                      <button
                        onClick={() => openNotesModal(ngo, 'approve')}
                        className="flex items-center gap-2 bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors"
                      >
                        <CheckCircle size={16} />
                        Approve with Notes
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Notes Modal */}
      {showNotesModal && selectedNGO && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md mx-4">
            <h3 className="text-lg font-semibold mb-4">
              {selectedNGO.action === 'approve' ? 'Approve' : 'Reject'} NGO: {selectedNGO.organization_name}
            </h3>
            
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Verification Notes {selectedNGO.action === 'reject' ? '(Required)' : '(Optional)'}
              </label>
              <textarea
                value={verificationNotes}
                onChange={(e) => setVerificationNotes(e.target.value)}
                placeholder={selectedNGO.action === 'approve' 
                  ? "Add any notes about the approval..." 
                  : "Please provide reason for rejection..."}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
                rows="4"
                required={selectedNGO.action === 'reject'}
              />
            </div>

            <div className="flex gap-3 justify-end">
              <button
                onClick={() => {
                  setShowNotesModal(false);
                  setSelectedNGO(null);
                  setVerificationNotes('');
                }}
                className="px-4 py-2 text-gray-600 hover:text-gray-800 transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={() => handleVerification(selectedNGO.id, selectedNGO.action)}
                disabled={selectedNGO.action === 'reject' && !verificationNotes.trim()}
                className={`px-4 py-2 rounded-lg text-white font-medium transition-colors ${
                  selectedNGO.action === 'approve' 
                    ? 'bg-green-600 hover:bg-green-700' 
                    : 'bg-red-600 hover:bg-red-700'
                } disabled:opacity-50 disabled:cursor-not-allowed`}
              >
                {selectedNGO.action === 'approve' ? 'Approve NGO' : 'Reject NGO'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Document Preview Modal */}
      {showDocumentModal && selectedDocument && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg w-full max-w-4xl mx-4 h-5/6 flex flex-col">
            <div className="flex items-center justify-between p-4 border-b">
              <h3 className="text-lg font-semibold">Document Preview: {selectedDocument.name}</h3>
              <button
                onClick={() => {
                  setShowDocumentModal(false);
                  setSelectedDocument(null);
                }}
                className="text-gray-500 hover:text-gray-700"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
            
            <div className="flex-1 p-4 bg-gray-50 overflow-auto">
              <div className="h-full bg-white rounded border-2 border-gray-300 flex items-center justify-center">
                <div className="text-center p-8 max-w-2xl">
                  <FileText size={64} className="mx-auto text-blue-600 mb-4" />
                  <h4 className="text-xl font-semibold text-gray-900 mb-4">Document Information</h4>
                  
                  <div className="bg-white border border-gray-200 rounded-lg p-6 mb-4 text-left">
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <p className="text-sm text-gray-500 mb-1">File Name</p>
                        <p className="font-medium text-gray-900">{selectedDocument.name}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-500 mb-1">Document Type</p>
                        <p className="font-medium text-gray-900">{selectedDocument.type?.toUpperCase() || 'PDF'}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-500 mb-1">File Size</p>
                        <p className="font-medium text-gray-900">
                          {selectedDocument.fileSize ? `${(selectedDocument.fileSize / 1024).toFixed(2)} KB` : 'N/A'}
                        </p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-500 mb-1">Uploaded</p>
                        <p className="font-medium text-gray-900">
                          {selectedDocument.uploadedAt ? new Date(selectedDocument.uploadedAt).toLocaleDateString() : 'N/A'}
                        </p>
                      </div>
                    </div>
                  </div>
                  
                  <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4">
                    <div className="flex items-start gap-3">
                      <svg className="w-5 h-5 text-blue-600 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                      </svg>
                      <div className="text-left">
                        <p className="text-blue-900 font-medium text-sm mb-1">Document Verification</p>
                        <p className="text-blue-800 text-sm">
                          This document has been uploaded by the NGO for verification purposes. 
                          Please download and review the document to verify its authenticity and completeness.
                        </p>
                      </div>
                    </div>
                  </div>
                  
                  {selectedDocument.previewText && (
                    <div className="bg-gray-50 border border-gray-200 rounded-lg p-4 text-left">
                      <p className="text-xs text-gray-500 mb-2">Document Preview:</p>
                      <pre className="text-sm text-gray-700 whitespace-pre-wrap font-mono">
                        {selectedDocument.previewText}
                      </pre>
                    </div>
                  )}
                </div>
              </div>
            </div>
            
            <div className="p-4 border-t bg-gray-50 flex justify-between">
              <div className="text-sm text-gray-600">
                Use this preview to verify the authenticity and completeness of the submitted document.
              </div>
              <div className="flex gap-2">
                <button
                  onClick={() => handleDownloadDocument(selectedDocument.ngoId, selectedDocument.name)}
                  className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors text-sm"
                >
                  Download Document
                </button>
                <button
                  onClick={() => {
                    setShowDocumentModal(false);
                    setSelectedDocument(null);
                  }}
                  className="px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors text-sm"
                >
                  Close Preview
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}