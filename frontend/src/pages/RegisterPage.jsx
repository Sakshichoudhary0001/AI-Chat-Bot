import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const RegisterPage = () => {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const { register } = useAuth();

  const handleSubmit = async (event) => {
    event.preventDefault();
    await register(name, email, password);
  };

  return (
    <div className="auth-page">
      <div className="auth-card card">
        <h2>Create an account</h2>
        <p className="small-muted">Start managing knowledge and AI conversations.</p>
        <form className="form-grid" onSubmit={handleSubmit}>
          <input className="input" value={name} onChange={(e) => setName(e.target.value)} placeholder="Full name" />
          <input className="input" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Email" />
          <input className="input" type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Password" />
          <button className="button" type="submit">Register</button>
        </form>
        <p className="small-muted" style={{ marginTop: '1rem' }}>
          Already registered? <Link to="/login">Login</Link>
        </p>
      </div>
    </div>
  );
};

export default RegisterPage;
