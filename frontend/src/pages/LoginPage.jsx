import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const LoginPage = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const { login } = useAuth();

  const handleSubmit = async (event) => {
    event.preventDefault();
    await login(email, password);
  };

  return (
    <div className="auth-page">
      <div className="auth-card card">
        <h2>Welcome back</h2>
        <p className="small-muted">Sign in to continue your AI conversations.</p>
        <form className="form-grid" onSubmit={handleSubmit}>
          <input className="input" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Email" />
          <input className="input" type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Password" />
          <button className="button" type="submit">Login</button>
        </form>
        <p className="small-muted" style={{ marginTop: '1rem' }}>
          Need an account? <Link to="/register">Register</Link>
        </p>
      </div>
    </div>
  );
};

export default LoginPage;
