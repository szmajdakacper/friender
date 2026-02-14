export default function Avatar({ url, username, size = 48, className = '' }) {
  if (url) {
    return (
      <img
        src={url}
        alt={username}
        className={`avatar ${className}`}
        style={{ width: size, height: size }}
      />
    );
  }

  const initials = (username || '?')
    .split('_')
    .map(p => p[0])
    .join('')
    .toUpperCase()
    .slice(0, 2);

  return (
    <div
      className={`avatar avatar-initials ${className}`}
      style={{ width: size, height: size, fontSize: size * 0.38 }}
    >
      {initials}
    </div>
  );
}
