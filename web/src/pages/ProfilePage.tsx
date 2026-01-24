import { useAuth } from "../context/AuthContext";

export default function ProfilePage() {
  const { user } = useAuth();

  if (!user) {
    return null;
  }

  return (
    <div className="page-container">
      <h1>Profile</h1>
      <div className="profile-card">
        <div className="profile-info">
          <h2>{user.username}</h2>
          <p>{user.email}</p>
          <p className="text-muted">
            Member since {new Date(user.created_at).toLocaleDateString()}
          </p>
        </div>
      </div>
      <p className="text-muted" style={{ marginTop: "2rem" }}>
        Profile settings and statistics coming soon.
      </p>
    </div>
  );
}
