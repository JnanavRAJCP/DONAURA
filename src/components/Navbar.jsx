import { Link, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";

function Navbar() {
  const navigate = useNavigate();
  const { isAuthenticated, user, loading, logout: authLogout } = useAuth();
  
  const handleLogout = async () => {
    await authLogout();
    navigate('/login');
  };
  return (
    <nav className="bg-primary text-white p-4 flex items-start justify-between">
      <div className="flex flex-col gap-2">
        <h1 className="text-xl font-bold">DONAURA</h1>
      </div>
      <div className="space-x-4 flex items-center">
        {loading ? (
          <div className="text-sm">Loading...</div>
        ) : isAuthenticated ? (
          <>
            <NavLink to="/" className={({isActive}) => isActive ? 'font-semibold underline' : ''}>Home</NavLink>
            <NavLink to="/campaigns" className={({isActive}) => isActive ? 'font-semibold underline' : ''}>Campaigns</NavLink>
            <NavLink to="/donate" className={({isActive}) => isActive ? 'font-semibold underline' : ''}>Donate</NavLink>
            <NavLink to="/social" className={({isActive}) => isActive ? 'font-semibold underline' : ''}>Social</NavLink>
            <NavLink to="/faqs" className={({isActive}) => isActive ? 'font-semibold underline' : ''}>FAQs</NavLink>
            
            {user?.role === 'Admin' && (
              <>
                <NavLink to="/dashboard" className={({isActive}) => isActive ? 'font-semibold underline' : ''}>Dashboard</NavLink>
                <NavLink to="/ngo-verification" className={({isActive}) => isActive ? 'font-semibold underline' : ''}>Verify NGOs</NavLink>
              </>
            )}

            <div className="relative inline-block text-left">
              <div className="flex items-center gap-2">
                <div className="flex flex-col items-end">
                  <span className="text-sm font-medium">{user?.first_name || user?.username || 'User'}</span>
                  <span className="text-xs opacity-80">
                    Role: {user?.role === 'Admin' && 'Admin'}
                    {user?.role === 'NGO' && 'NGO'}
                    {user?.role === 'Benificiary' && 'NGO'}
                    {user?.role === 'User' && 'Donor'}
                  </span>
                </div>
                <button onClick={handleLogout} className="ml-2 bg-white/20 hover:bg-white/30 px-3 py-1 rounded text-sm">Logout</button>
              </div>
            </div>
          </>
        ) : (
          <>
            <NavLink to="/login" className={({isActive}) => isActive ? 'font-semibold underline' : ''}>Login</NavLink>
            <NavLink to="/register" className={({isActive}) => isActive ? 'font-semibold underline' : ''}>Register</NavLink>
          </>
        )}
      </div>
    </nav>
  );
}

export default Navbar;
