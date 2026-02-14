import { useState, useEffect } from 'react';
import { api } from '../api';
import Avatar from '../components/Avatar';

export default function Discover() {
  const [candidates, setCandidates] = useState([]);
  const [index, setIndex] = useState(0);
  const [matchAlert, setMatchAlert] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api('/discover')
      .then(data => setCandidates(data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  async function handleSwipe(isRight) {
    const candidate = candidates[index];
    setMatchAlert('');
    try {
      const result = await api('/swipes', {
        method: 'POST',
        body: { user_id: candidate.id, is_right: isRight },
      });
      if (result.is_match) {
        setMatchAlert(`It's a match with ${candidate.username}!`);
      }
    } catch {
      // already swiped or error — move on
    }
    setIndex(prev => prev + 1);
  }

  if (loading) return <div className="loading">Loading...</div>;

  const candidate = candidates[index];

  if (!candidate) {
    return (
      <div className="page discover-page">
        <h1>Discover</h1>
        <div className="empty-state">No more people to discover. Check back later!</div>
      </div>
    );
  }

  return (
    <div className="page discover-page">
      <h1>Discover</h1>
      {matchAlert && <div className="match-alert">{matchAlert}</div>}
      <div className="candidate-card">
        <Avatar url={candidate.avatar_url} username={candidate.username} size={120} className="candidate-avatar" />
        <h2>{candidate.username}</h2>
        {candidate.age && <p className="candidate-age">Age: {candidate.age}</p>}
        {candidate.bio && <p className="candidate-bio">{candidate.bio}</p>}
        {candidate.common_interests_count > 0 && (
          <p className="common-interests">
            {candidate.common_interests_count} common interest{candidate.common_interests_count > 1 ? 's' : ''}
          </p>
        )}
        {candidate.interests?.length > 0 && (
          <div className="candidate-interests">
            {candidate.interests.map(i => (
              <span key={i.id} className="interest-tag">{i.name}</span>
            ))}
          </div>
        )}
        <div className="swipe-buttons">
          <button onClick={() => handleSwipe(false)} className="btn-skip">Skip</button>
          <button onClick={() => handleSwipe(true)} className="btn-like">Like</button>
        </div>
      </div>
    </div>
  );
}
