import { useState, useEffect, useRef } from 'react';
import { api } from '../api';
import { useAuth } from '../context/AuthContext';
import Avatar from '../components/Avatar';

export default function Profile() {
  const { user, setUser } = useAuth();
  const [bio, setBio] = useState('');
  const [age, setAge] = useState('');
  const [avatarUrl, setAvatarUrl] = useState('');
  const [allInterests, setAllInterests] = useState([]);
  const [selectedIds, setSelectedIds] = useState(new Set());
  const [message, setMessage] = useState('');
  const [uploading, setUploading] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const fileInputRef = useRef(null);

  useEffect(() => {
    if (user) {
      setBio(user.bio || '');
      setAge(user.age || '');
      setAvatarUrl(user.avatar_url || '');
      setSelectedIds(new Set(user.interests?.map(i => i.id) || []));
    }
    api('/interests').then(setAllInterests).catch(() => {});
  }, [user]);

  async function uploadFile(file) {
    if (!file) return;
    setUploading(true);
    setMessage('');
    try {
      const formData = new FormData();
      formData.append('file', file);

      const token = localStorage.getItem('token');
      const res = await fetch('/api/upload', {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
        body: formData,
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: 'Upload failed' }));
        throw new Error(err.detail || 'Upload failed');
      }

      const { url } = await res.json();
      setAvatarUrl(url);

      const updated = await api('/me', {
        method: 'PUT',
        body: { avatar_url: url },
      });
      setUser(updated);
      setMessage('Avatar updated!');
    } catch (err) {
      setMessage(err.message);
    } finally {
      setUploading(false);
    }
  }

  function handleFileSelect(e) {
    uploadFile(e.target.files[0]);
  }

  function handleDrop(e) {
    e.preventDefault();
    setDragOver(false);
    uploadFile(e.dataTransfer.files[0]);
  }

  function handleDragOver(e) {
    e.preventDefault();
    setDragOver(true);
  }

  function handleDragLeave() {
    setDragOver(false);
  }

  async function handleProfileSave(e) {
    e.preventDefault();
    setMessage('');
    try {
      const updated = await api('/me', {
        method: 'PUT',
        body: { bio, age: age ? Number(age) : null, avatar_url: avatarUrl },
      });
      setUser(updated);
      setMessage('Profile saved!');
    } catch (err) {
      setMessage(err.message);
    }
  }

  function toggleInterest(id) {
    setSelectedIds(prev => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  async function handleInterestsSave() {
    setMessage('');
    try {
      const interests = await api('/me/interests', {
        method: 'PUT',
        body: { interest_ids: [...selectedIds] },
      });
      setUser(prev => ({ ...prev, interests }));
      setMessage('Interests saved!');
    } catch (err) {
      setMessage(err.message);
    }
  }

  const grouped = allInterests.reduce((acc, i) => {
    (acc[i.category] = acc[i.category] || []).push(i);
    return acc;
  }, {});

  return (
    <div className="page profile-page">
      <h1>Profile</h1>
      {message && <p className="message">{message}</p>}

      <div
        className={`upload-zone${dragOver ? ' drag-over' : ''}`}
        onClick={() => fileInputRef.current?.click()}
        onDrop={handleDrop}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
      >
        <Avatar url={avatarUrl} username={user?.username} size={120} />
        <div className="upload-overlay">
          {uploading ? 'Uploading...' : 'Change photo'}
        </div>
        <input
          ref={fileInputRef}
          type="file"
          accept="image/*"
          onChange={handleFileSelect}
          hidden
        />
      </div>

      <form onSubmit={handleProfileSave} className="profile-form">
        <label>
          Bio
          <textarea value={bio} onChange={e => setBio(e.target.value)} rows={3} />
        </label>
        <label>
          Age
          <input type="number" value={age} onChange={e => setAge(e.target.value)} min={18} />
        </label>
        <button type="submit" className="btn-primary">Save Profile</button>
      </form>

      <h2>Interests</h2>
      <div className="interests-grid">
        {Object.entries(grouped).map(([category, interests]) => (
          <div key={category} className="interest-category">
            <h3>{category}</h3>
            {interests.map(i => (
              <label key={i.id} className="interest-checkbox">
                <input
                  type="checkbox"
                  checked={selectedIds.has(i.id)}
                  onChange={() => toggleInterest(i.id)}
                />
                {i.name}
              </label>
            ))}
          </div>
        ))}
      </div>
      <button onClick={handleInterestsSave} className="btn-primary">Save Interests</button>
    </div>
  );
}
