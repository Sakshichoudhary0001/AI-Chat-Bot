import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const Navigation = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  return (
    <nav className="navbar card">
      <div>
        <strong>AI Chatbot</strong>
        <div className="small-muted">General AI, documents, and knowledge assistant</div>
      </div>
      <div className="nav-links">
        <Link to="/chat">Chat</Link>
        <Link to="/documents">Documents</Link>
        <Link to="/admin">Admin</Link>
        {user ? <button className="button secondary" onClick={logout}>Logout</button> : <button className="button" onClick={() => navigate('/login')}>Login</button>}
      </div>
    </nav>
  );
};

export default Navigation;
