import { useState } from 'react';

export default function DocumentUpload({ onDocumentsUploaded, email }) {
  const [documents, setDocuments] = useState({
    registration_certificate: null,
    tax_exemption: null,
    pan_card: null,
    additional_docs: []
  });
  const [uploading, setUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState('');

  const documentTypes = [
    { key: 'registration_certificate', label: 'Registration Certificate *', required: true },
    { key: 'tax_exemption', label: '80G/12A Tax Exemption Certificate *', required: true },
    { key: 'pan_card', label: 'PAN Card *', required: true },
  ];

  const handleFileChange = (key, file) => {
    if (file) {
      // Validate file type
      const allowedTypes = ['application/pdf', 'image/jpeg', 'image/png'];
      if (!allowedTypes.includes(file.type)) {
        setUploadStatus('Only PDF, JPG, and PNG files are allowed');
        return;
      }

      // Validate file size (5MB max)
      if (file.size > 5 * 1024 * 1024) {
        setUploadStatus('File size must be less than 5MB');
        return;
      }

      setDocuments(prev => ({
        ...prev,
        [key]: file
      }));
      setUploadStatus('');
    }
  };

  const handleAdditionalFileChange = (files) => {
    const validFiles = [];
    for (let file of files) {
      // Validate file type
      const allowedTypes = ['application/pdf', 'image/jpeg', 'image/png'];
      if (!allowedTypes.includes(file.type)) {
        setUploadStatus('Only PDF, JPG, and PNG files are allowed');
        return;
      }

      // Validate file size (5MB max)
      if (file.size > 5 * 1024 * 1024) {
        setUploadStatus('File size must be less than 5MB');
        return;
      }

      validFiles.push(file);
    }

    setDocuments(prev => ({
      ...prev,
      additional_docs: validFiles
    }));
    setUploadStatus('');
  };

  const uploadDocuments = async () => {
    // Check required documents
    const requiredDocs = ['registration_certificate', 'tax_exemption', 'pan_card'];
    for (let docKey of requiredDocs) {
      if (!documents[docKey]) {
        setUploadStatus(`Please upload ${documentTypes.find(d => d.key === docKey)?.label}`);
        return;
      }
    }

    setUploading(true);
    setUploadStatus('Uploading documents...');

    try {
      const formData = new FormData();
      formData.append('email', email);

      // Add required documents
      for (let docKey of requiredDocs) {
        if (documents[docKey]) {
          formData.append(docKey, documents[docKey]);
        }
      }

      // Add additional documents
      documents.additional_docs.forEach((file, index) => {
        formData.append(`additional_doc_${index}`, file);
      });

      const response = await fetch('http://localhost:8000/api/auth/upload-documents/', {
        method: 'POST',
        body: formData,
      });

      const result = await response.json();

      if (result.success) {
        setUploadStatus('Documents uploaded successfully!');
        onDocumentsUploaded(result.files);
      } else {
        setUploadStatus(result.message || 'Upload failed');
      }
    } catch (error) {
      console.error('Upload error:', error);
      setUploadStatus('Network error. Please try again.');
    } finally {
      setUploading(false);
    }
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <div className="space-y-6">
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <h3 className="text-lg font-semibold text-blue-800 mb-2">📄 NGO Verification Documents</h3>
        <p className="text-sm text-blue-700">
          Please upload the following documents for NGO verification. All documents should be clear and readable.
        </p>
      </div>

      {/* Required Documents */}
      <div className="space-y-4">
        {documentTypes.map((docType) => (
          <div key={docType.key} className="space-y-2">
            <label className="block text-sm font-medium text-gray-700">
              {docType.label}
            </label>
            <div className="flex items-center space-x-3">
              <input
                type="file"
                accept=".pdf,.jpg,.jpeg,.png"
                onChange={(e) => handleFileChange(docType.key, e.target.files[0])}
                className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-medium file:bg-primary file:text-white hover:file:bg-primary-dark"
              />
              {documents[docType.key] && (
                <span className="text-sm text-green-600 flex items-center">
                  ✅ {documents[docType.key].name} ({formatFileSize(documents[docType.key].size)})
                </span>
              )}
            </div>
          </div>
        ))}

        {/* Additional Documents */}
        <div className="space-y-2">
          <label className="block text-sm font-medium text-gray-700">
            Additional Documents (Optional)
          </label>
          <input
            type="file"
            accept=".pdf,.jpg,.jpeg,.png"
            multiple
            onChange={(e) => handleAdditionalFileChange(Array.from(e.target.files))}
            className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-medium file:bg-gray-100 file:text-gray-700 hover:file:bg-gray-200"
          />
          {documents.additional_docs.length > 0 && (
            <div className="text-sm text-green-600">
              ✅ {documents.additional_docs.length} additional document(s) selected
            </div>
          )}
        </div>
      </div>

      {/* Upload Status */}
      {uploadStatus && (
        <div className={`p-3 rounded-lg text-sm ${
          uploadStatus.includes('success') 
            ? 'bg-green-50 border border-green-200 text-green-700'
            : uploadStatus.includes('Uploading')
            ? 'bg-blue-50 border border-blue-200 text-blue-700'
            : 'bg-red-50 border border-red-200 text-red-700'
        }`}>
          {uploadStatus}
        </div>
      )}

      {/* Upload Button */}
      <button
        onClick={uploadDocuments}
        disabled={uploading}
        className="btn-primary w-full disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {uploading ? 'Uploading Documents...' : 'Upload Documents'}
      </button>

      <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
        <h4 className="font-medium text-gray-800 mb-2">📋 Document Requirements:</h4>
        <ul className="text-sm text-gray-600 space-y-1">
          <li>• File formats: PDF, JPG, PNG only</li>
          <li>• Maximum file size: 5MB per document</li>
          <li>• Documents should be clear and readable</li>
          <li>• Registration Certificate must be valid and current</li>
          <li>• Tax exemption certificates (80G/12A) if applicable</li>
        </ul>
      </div>
    </div>
  );
}