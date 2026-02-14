import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api';
import Avatar from '../components/Avatar';

export default function Matches() {
  const [matches, setMatches] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api('/matches')
      .then(setMatches)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="loading">Loading...</div>;

  return (
    <div className="page matches-page">
      <h1>Matches</h1>
      {matches.length === 0 ? (
        <div className="empty-state">No matches yet. Keep swiping!</div>
      ) : (
        <div className="matches-list">
          {matches.map(match => (
            <div key={match.id} className="match-card">
              <Avatar url={match.user.avatar_url} username={match.user.username} size={52} className="match-avatar" />
              <div className="match-info">
                <h3>{match.user.username}</h3>
                {match.user.bio && <p>{match.user.bio}</p>}
              </div>
              <Link to={`/matches/${match.id}/chat`} className="btn-primary btn-chat">
                Chat
              </Link>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
