import { createContext, useContext, useState, useEffect } from 'react';
import { api } from '../api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(() => localStorage.getItem('token'));
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (token) {
      api('/me')
        .then(setUser)
        .catch(() => {
          localStorage.removeItem('token');
          setToken(null);
        })
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  async function login(email, password) {
    const data = await api('/login', {
      method: 'POST',
      body: { email, password },
    });
    localStorage.setItem('token', data.access_token);
    setToken(data.access_token);
    const me = await api('/me', {
      headers: { Authorization: `Bearer ${data.access_token}` },
    });
    setUser(me);
  }

  async function register(email, username, password) {
    await api('/register', {
      method: 'POST',
      body: { email, username, password },
    });
    await login(email, password);
  }

  function logout() {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
  }

  return (
    <AuthContext.Provider value={{ user, token, loading, login, register, logout, setUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
