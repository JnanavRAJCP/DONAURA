import { Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider, useAuth } from "./contexts/AuthContext";
import ErrorBoundary from "./components/ErrorBoundary";
import LoadingSpinner from "./components/LoadingSpinner";
import Navbar from "./components/Navbar";
import Footer from "./components/Footer";
import Home from "./pages/Home";
import Donate from "./pages/Donate";
import Dashboard from "./pages/Dashboard";
import Campaigns from "./pages/Campaigns";
import CampaignDetails from "./pages/CampaignDetails";
import Login from "./pages/Login";
import Register from "./pages/Register";
import FAQs from "./pages/FAQs";
import Social from "./pages/Social";
import NGOVerification from "./pages/NGOVerification";
import CreateCampaignPage from "./pages/CreateCampaignPage";

function App() {
  return (
    <ErrorBoundary>
      <AuthProvider>
        <div className="min-h-screen flex flex-col">
          <Navbar />
          <main className="flex-grow p-4 sm:p-6">
            <Routes>
              <Route path="/login" element={<Login />} />
              <Route path="/register" element={<Register />} />

              <Route path="/" element={<RequireAuth><Home /></RequireAuth>} />
              <Route path="/campaigns" element={<RequireAuth><Campaigns /></RequireAuth>} />
              <Route path="/campaigns/:id" element={<RequireAuth><CampaignDetails /></RequireAuth>} />
              <Route path="/create-campaign" element={<RequireAuth roles={["Admin", "NGO"]}><CreateCampaignPage /></RequireAuth>} />
              <Route path="/dashboard" element={<RequireAuth roles={["Admin"]}><Dashboard /></RequireAuth>} />
              <Route path="/ngo-verification" element={<RequireAuth roles={["Admin"]}><NGOVerification /></RequireAuth>} />
              <Route path="/donate" element={<RequireAuth><Donate /></RequireAuth>} />
              <Route path="/faqs" element={<RequireAuth><FAQs /></RequireAuth>} />
              <Route path="/social" element={<RequireAuth><Social /></RequireAuth>} />

              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </main>
          <Footer />
        </div>
      </AuthProvider>
    </ErrorBoundary>
  );
}

export default App;

function RequireAuth({ children, roles }) {
  const { isAuthenticated, user, loading } = useAuth();
  
  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-64">
        <LoadingSpinner size="lg" text="Loading..." />
      </div>
    );
  }
  
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  
  if (roles && roles.length > 0 && !roles.includes(user?.role)) {
    if (typeof window !== 'undefined') {
      try { 
        window.localStorage.setItem('toast', 'Access denied for your role'); 
      } catch {}
    }
    return <Navigate to="/" replace />;
  }
  
  return children;
}
