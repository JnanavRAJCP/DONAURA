import { useState, useEffect } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import DocumentUpload from "../components/DocumentUpload";

export default function Register() {
  const navigate = useNavigate();
  const { register, isAuthenticated } = useAuth();
  const [form, setForm] = useState({
    username: "",
    email: "",
    password: "",
    password_confirm: "",
    first_name: "",
    role: "User",
    organization_name: "",
    registration_number: "",
    website_url: "",
    phone_number: ""
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [otpSent, setOtpSent] = useState(false);
  const [otp, setOtp] = useState("");
  const [otpLoading, setOtpLoading] = useState(false);
  const [documentsUploaded, setDocumentsUploaded] = useState(false);
  const [uploadedFiles, setUploadedFiles] = useState([]);

  // Check if user is already logged in
  useEffect(() => {
    if (isAuthenticated) {
      navigate('/', { replace: true });
    }
  }, [isAuthenticated, navigate]);

  const onChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  // Validation functions
  const validateName = (name) => {
    if (!name) return { valid: false, message: "Name is required" };
    if (/\d/.test(name)) return { valid: false, message: "Name cannot contain numbers" };
    if (name.length < 2) return { valid: false, message: "Name must be at least 2 characters" };
    return { valid: true };
  };

  const validatePassword = (password) => {
    if (!password) return { valid: false, message: "Password is required" };
    if (password.length < 8) return { valid: false, message: "Password must be at least 8 characters long" };
    if (!/[A-Z]/.test(password)) return { valid: false, message: "Password must contain at least one uppercase letter" };
    if (!/[a-z]/.test(password)) return { valid: false, message: "Password must contain at least one lowercase letter" };
    if (!/[0-9]/.test(password)) return { valid: false, message: "Password must contain at least one number" };
    if (!/[!@#$%^&*(),.?":{}|<>]/.test(password)) return { valid: false, message: "Password must contain at least one special character (!@#$%^&*)" };
    return { valid: true };
  };

  const validateEmail = (email) => {
    if (!email) return { valid: false, message: "Email is required" };
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) return { valid: false, message: "Please enter a valid email address" };
    return { valid: true };
  };

  const onSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    // Comprehensive validation
    if (!form.username || !form.email || !form.password) {
      setError("Please fill in all required fields");
      setLoading(false);
      return;
    }

    // Validate full name if provided
    if (form.first_name) {
      const nameValidation = validateName(form.first_name);
      if (!nameValidation.valid) {
        setError(nameValidation.message);
        setLoading(false);
        return;
      }
    }

    // Validate email
    const emailValidation = validateEmail(form.email);
    if (!emailValidation.valid) {
      setError(emailValidation.message);
      setLoading(false);
      return;
    }

    // Validate password strength
    const passwordValidation = validatePassword(form.password);
    if (!passwordValidation.valid) {
      setError(passwordValidation.message);
      setLoading(false);
      return;
    }

    if (form.password !== form.password_confirm) {
      setError("Passwords do not match");
      setLoading(false);
      return;
    }

    // NGO-specific validation
    if (form.role === 'NGO') {
      if (!form.organization_name) {
        setError("Organization name is required for NGO registration");
        setLoading(false);
        return;
      }
      if (!documentsUploaded) {
        setError("Please upload required documents for NGO verification");
        setLoading(false);
        return;
      }
    }

    try {
      // Use AuthContext register function
      const result = await register(form);

      if (result.success && result.otp_sent) {
        setOtpSent(true);
        setError("");
      } else if (result.success) {
        // Registration completed - user is now authenticated
        navigate('/', { replace: true });
      } else {
        setError(result.message || 'Registration failed');
      }
    } catch (error) {
      console.error('Registration error:', error);
      setError(error.message || 'Network error. Please check if the backend server is running.');
    } finally {
      setLoading(false);
    }
  };

  const verifyOtp = async (e) => {
    e.preventDefault();
    setError("");
    setOtpLoading(true);

    if (!otp || otp.length !== 6) {
      setError("Please enter a valid 6-digit OTP");
      setOtpLoading(false);
      return;
    }

    try {
      // Send registration with OTP using AuthContext
      const result = await register({
        ...form,
        otp: otp
      });

      if (result.success) {
        // User is now authenticated
        navigate('/', { replace: true });
      } else {
        setError(result.message || 'OTP verification failed');
      }
    } catch (error) {
      console.error('OTP verification error:', error);
      setError(error.message || 'Network error. Please try again.');
    } finally {
      setOtpLoading(false);
    }
  };

  return (
    <div className="space-y-6 max-w-2xl mx-auto">
      <div className="max-w-md mx-auto card p-6">
        <h1 className="text-2xl font-bold mb-4">Create Account</h1>

        {!otpSent ? (
          <form onSubmit={onSubmit} className="space-y-4">
          <div className="space-y-2">
            <label htmlFor="first_name" className="block text-sm font-medium text-gray-700">
              Full Name
            </label>
            <input
              id="first_name"
              type="text"
              name="first_name"
              value={form.first_name}
              onChange={onChange}
              className="border border-gray-300 rounded-xl px-3 py-2 w-full focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-colors"
              placeholder="Your full name"
              autoComplete="name"
            />
            {form.first_name && /\d/.test(form.first_name) && (
              <div className="text-xs text-red-600">
                ⚠️ Name cannot contain numbers
              </div>
            )}
          </div>

          <div className="space-y-2">
            <label htmlFor="username" className="block text-sm font-medium text-gray-700">
              Username *
            </label>
            <input
              id="username"
              type="text"
              name="username"
              value={form.username}
              onChange={onChange}
              className="border border-gray-300 rounded-xl px-3 py-2 w-full focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-colors"
              placeholder="Choose a username"
              required
              autoComplete="username"
            />
          </div>

          <div className="space-y-2">
            <label htmlFor="email" className="block text-sm font-medium text-gray-700">
              Email Address *
            </label>
            <input
              id="email"
              type="email"
              name="email"
              value={form.email}
              onChange={onChange}
              className="border border-gray-300 rounded-xl px-3 py-2 w-full focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-colors"
              placeholder="you@example.com"
              required
              autoComplete="email"
            />
          </div>

          <div className="space-y-2">
            <label htmlFor="role" className="block text-sm font-medium text-gray-700">
              Account Type
            </label>
            <select
              id="role"
              name="role"
              value={form.role}
              onChange={onChange}
              className="border border-gray-300 rounded-xl px-3 py-2 w-full focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-colors"
            >
              <option value="User">Individual Donor</option>
              <option value="NGO">NGO Organization</option>
            </select>
          </div>

          {/* NGO-specific fields */}
          {form.role === 'NGO' && (
            <>
              <div className="space-y-2">
                <label htmlFor="organization_name" className="block text-sm font-medium text-gray-700">
                  Organization Name *
                </label>
                <input
                  id="organization_name"
                  type="text"
                  name="organization_name"
                  value={form.organization_name}
                  onChange={onChange}
                  className="border border-gray-300 rounded-xl px-3 py-2 w-full focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-colors"
                  placeholder="Your NGO/Organization name"
                  required
                />
              </div>

              <div className="space-y-2">
                <label htmlFor="registration_number" className="block text-sm font-medium text-gray-700">
                  Registration Number
                </label>
                <input
                  id="registration_number"
                  type="text"
                  name="registration_number"
                  value={form.registration_number}
                  onChange={onChange}
                  className="border border-gray-300 rounded-xl px-3 py-2 w-full focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-colors"
                  placeholder="Government registration number"
                />
              </div>

              <div className="space-y-2">
                <label htmlFor="website_url" className="block text-sm font-medium text-gray-700">
                  Website URL
                </label>
                <input
                  id="website_url"
                  type="url"
                  name="website_url"
                  value={form.website_url}
                  onChange={onChange}
                  className="border border-gray-300 rounded-xl px-3 py-2 w-full focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-colors"
                  placeholder="https://your-organization.org"
                />
              </div>

              <div className="space-y-2">
                <label htmlFor="phone_number" className="block text-sm font-medium text-gray-700">
                  Phone Number *
                </label>
                <input
                  id="phone_number"
                  type="tel"
                  name="phone_number"
                  value={form.phone_number}
                  onChange={onChange}
                  className="border border-gray-300 rounded-xl px-3 py-2 w-full focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-colors"
                  placeholder="+91 98765 43210"
                  required
                  pattern="[+]?[0-9\s-]+"
                  title="Please enter a valid phone number"
                />
                <p className="text-xs text-gray-500">
                  Include country code (e.g., +91 for India)
                </p>
              </div>
            </>
          )}

          {/* Document Upload for NGOs */}
          {form.role === 'NGO' && (
            <div className="border-t pt-4">
              <DocumentUpload 
                email={form.email}
                onDocumentsUploaded={(files) => {
                  setDocumentsUploaded(true);
                  setUploadedFiles(files);
                }}
              />
            </div>
          )}

          <div className="space-y-2">
            <label htmlFor="password" className="block text-sm font-medium text-gray-700">
              Password *
            </label>
            <input
              id="password"
              type="password"
              name="password"
              value={form.password}
              onChange={onChange}
              className="border border-gray-300 rounded-xl px-3 py-2 w-full focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-colors"
              placeholder="••••••••"
              required
              autoComplete="new-password"
            />
            <div className="text-xs text-gray-600 bg-gray-50 p-2 rounded">
              <div className="font-medium mb-1">Password must contain:</div>
              <ul className="space-y-1">
                <li className={form.password.length >= 8 ? 'text-green-600' : 'text-gray-500'}>
                  {form.password.length >= 8 ? '✓' : '○'} At least 8 characters
                </li>
                <li className={/[A-Z]/.test(form.password) ? 'text-green-600' : 'text-gray-500'}>
                  {/[A-Z]/.test(form.password) ? '✓' : '○'} One uppercase letter (A-Z)
                </li>
                <li className={/[a-z]/.test(form.password) ? 'text-green-600' : 'text-gray-500'}>
                  {/[a-z]/.test(form.password) ? '✓' : '○'} One lowercase letter (a-z)
                </li>
                <li className={/[0-9]/.test(form.password) ? 'text-green-600' : 'text-gray-500'}>
                  {/[0-9]/.test(form.password) ? '✓' : '○'} One number (0-9)
                </li>
                <li className={/[!@#$%^&*(),.?":{}|<>]/.test(form.password) ? 'text-green-600' : 'text-gray-500'}>
                  {/[!@#$%^&*(),.?":{}|<>]/.test(form.password) ? '✓' : '○'} One special character (!@#$%^&*)
                </li>
              </ul>
            </div>
          </div>

          <div className="space-y-2">
            <label htmlFor="password_confirm" className="block text-sm font-medium text-gray-700">
              Confirm Password *
            </label>
            <input
              id="password_confirm"
              type="password"
              name="password_confirm"
              value={form.password_confirm}
              onChange={onChange}
              className="border border-gray-300 rounded-xl px-3 py-2 w-full focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-colors"
              placeholder="••••••••"
              required
              autoComplete="new-password"
            />
          </div>

          {error && (
            <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-sm text-red-600">
              {error}
            </div>
          )}

          <button
            type="submit"
            className="btn-primary w-full disabled:opacity-50 disabled:cursor-not-allowed"
            disabled={loading}
          >
            {loading ? 'Sending OTP...' : form.role === 'NGO' ? 'Send OTP (NGO Verification Required)' : 'Send OTP'}
          </button>
        </form>
        ) : (
          <form onSubmit={verifyOtp} className="space-y-4">
            <div className="text-center mb-4">
              <h3 className="text-lg font-semibold text-green-600">📧 OTP Sent!</h3>
              <p className="text-sm text-gray-600 mt-2">
                We've sent a 6-digit verification code to <strong>{form.email}</strong>
              </p>
            </div>

            <div className="space-y-2">
              <label htmlFor="otp" className="block text-sm font-medium text-gray-700">
                Enter OTP *
              </label>
              <input
                id="otp"
                type="text"
                value={otp}
                onChange={(e) => setOtp(e.target.value.replace(/\D/g, '').slice(0, 6))}
                className="border border-gray-300 rounded-xl px-3 py-2 w-full focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-colors text-center text-2xl font-mono tracking-widest"
                placeholder="000000"
                maxLength="6"
                required
              />
              <p className="text-xs text-gray-500">OTP is valid for 10 minutes</p>
            </div>

            {error && (
              <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-sm text-red-600">
                {error}
              </div>
            )}

            <button
              type="submit"
              className="btn-primary w-full disabled:opacity-50 disabled:cursor-not-allowed"
              disabled={otpLoading}
            >
              {otpLoading ? 'Verifying...' : 'Verify OTP & Create Account'}
            </button>

            <div className="text-center">
              <button
                type="button"
                onClick={() => {
                  setOtpSent(false);
                  setOtp("");
                  setError("");
                }}
                className="text-sm text-gray-600 hover:text-gray-800"
              >
                ← Back to Registration Form
              </button>
            </div>
          </form>
        )}

        <div className="mt-6 text-center">
          <p className="text-sm text-gray-600">
            Already have an account? <Link to="/login" className="text-primary font-medium hover:underline">Sign in here</Link>
          </p>
        </div>
      </div>

      <div className="card p-6">
        <h2 className="text-lg font-semibold mb-2">Join Our Community</h2>
        <p className="text-gray-700">
          Create your account to start making a difference. Whether you're an individual donor
          or NGO organization, our platform connects you with meaningful causes and transparent donation processes.
        </p>
        {form.role === 'NGO' && (
          <div className="mt-4 p-3 bg-amber-50 border border-amber-200 rounded-lg">
            <p className="text-sm text-amber-800">
              <strong>📋 NGO Verification:</strong> Your account will be pending verification after registration. 
              Our admin team will review your documents and approve your account within 2-3 business days.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}