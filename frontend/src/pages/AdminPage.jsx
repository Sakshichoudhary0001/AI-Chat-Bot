import { useEffect, useState } from 'react';
import api from '../api/client';

const AdminPage = () => {
  const [users, setUsers] = useState([]);
  const [analytics, setAnalytics] = useState(null);

  useEffect(() => {
    const load = async () => {
      const [usersResponse, analyticsResponse] = await Promise.all([api.get('/admin/users'), api.get('/admin/analytics')]);
      setUsers(usersResponse.data);
      setAnalytics(analyticsResponse.data);
    };
    load();
  }, []);

  return (
    <div className="container">
      <div className="grid">
        <div className="card" style={{ padding: '1rem' }}>
          <h3>Analytics</h3>
          {analytics ? (
            <div className="form-grid">
              <div>Users: {analytics.users}</div>
              <div>Conversations: {analytics.conversations}</div>
              <div>Messages: {analytics.messages}</div>
            </div>
          ) : (
            <div className="small-muted">Loading analytics...</div>
          )}
        </div>
        <div className="card" style={{ padding: '1rem' }}>
          <h3>User management</h3>
          {users.map((user) => (
            <div key={user.id} className="list-item" style={{ marginBottom: '0.5rem' }}>
              <div>
                <strong>{user.name}</strong>
                <div className="small-muted">{user.email}</div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default AdminPage;
