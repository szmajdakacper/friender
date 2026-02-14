import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import Avatar from './Avatar';

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  if (!user) return null;

  function handleLogout() {
    logout();
    navigate('/login');
  }

  return (
    <nav className="navbar">
      <div className="navbar-brand">Friender</div>
      <div className="navbar-links">
        <NavLink to="/discover">Discover</NavLink>
        <NavLink to="/matches">Matches</NavLink>
        <NavLink to="/profile" className="nav-profile-link">
          <Avatar url={user.avatar_url} username={user.username} size={28} />
          Profile
        </NavLink>
        <button onClick={handleLogout} className="btn-logout">Logout</button>
      </div>
    </nav>
  );
}
