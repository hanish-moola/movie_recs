import { useState, useEffect, FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { getUserStats, updateEmail, updatePassword, deleteAccount, UserStats } from "../api/profile";

export default function ProfilePage() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [stats, setStats] = useState<UserStats | null>(null);
  const [statsLoading, setStatsLoading] = useState(true);

  // Email form
  const [newEmail, setNewEmail] = useState("");
  const [emailPassword, setEmailPassword] = useState("");
  const [emailError, setEmailError] = useState("");
  const [emailSuccess, setEmailSuccess] = useState("");
  const [emailLoading, setEmailLoading] = useState(false);

  // Password form
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [passwordError, setPasswordError] = useState("");
  const [passwordSuccess, setPasswordSuccess] = useState("");
  const [passwordLoading, setPasswordLoading] = useState(false);

  // Delete account
  const [deletePassword, setDeletePassword] = useState("");
  const [deleteError, setDeleteError] = useState("");
  const [deleteLoading, setDeleteLoading] = useState(false);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);

  useEffect(() => {
    const loadStats = async () => {
      try {
        const data = await getUserStats();
        setStats(data);
      } catch {
        // Silently fail
      } finally {
        setStatsLoading(false);
      }
    };

    loadStats();
  }, []);

  const handleEmailUpdate = async (e: FormEvent) => {
    e.preventDefault();
    setEmailError("");
    setEmailSuccess("");
    setEmailLoading(true);

    try {
      await updateEmail(newEmail, emailPassword);
      setEmailSuccess("Email updated successfully");
      setNewEmail("");
      setEmailPassword("");
    } catch (err) {
      setEmailError(err instanceof Error ? err.message : "Update failed");
    } finally {
      setEmailLoading(false);
    }
  };

  const handlePasswordUpdate = async (e: FormEvent) => {
    e.preventDefault();
    setPasswordError("");
    setPasswordSuccess("");

    if (newPassword !== confirmPassword) {
      setPasswordError("Passwords do not match");
      return;
    }

    setPasswordLoading(true);

    try {
      await updatePassword(currentPassword, newPassword);
      setPasswordSuccess("Password updated successfully");
      setCurrentPassword("");
      setNewPassword("");
      setConfirmPassword("");
    } catch (err) {
      setPasswordError(err instanceof Error ? err.message : "Update failed");
    } finally {
      setPasswordLoading(false);
    }
  };

  const handleDeleteAccount = async () => {
    setDeleteError("");
    setDeleteLoading(true);

    try {
      await deleteAccount(deletePassword);
      logout();
      navigate("/");
    } catch (err) {
      setDeleteError(err instanceof Error ? err.message : "Delete failed");
    } finally {
      setDeleteLoading(false);
    }
  };

  if (!user) {
    return null;
  }

  return (
    <div className="page-container">
      <h1>Profile</h1>

      {/* User Info */}
      <section className="section-card" style={{ marginBottom: "1.5rem" }}>
        <h2>Account Info</h2>
        <div className="profile-info">
          <p><strong>Username:</strong> {user.username}</p>
          <p><strong>Email:</strong> {user.email}</p>
          <p className="text-muted">
            Member since {new Date(user.created_at).toLocaleDateString()}
          </p>
        </div>
      </section>

      {/* Stats */}
      <section className="section-card" style={{ marginBottom: "1.5rem" }}>
        <h2>Statistics</h2>
        {statsLoading ? (
          <p className="text-muted">Loading stats...</p>
        ) : stats && stats.total_favorites > 0 ? (
          <div>
            <p><strong>Total Favorites:</strong> {stats.total_favorites}</p>
            {stats.average_rating && (
              <p><strong>Average Rating:</strong> {stats.average_rating.toFixed(1)} / 10</p>
            )}
            {Object.keys(stats.genre_counts).length > 0 && (
              <div style={{ marginTop: "1rem" }}>
                <p><strong>Top Genres:</strong></p>
                <div className="pill-row">
                  {Object.entries(stats.genre_counts).slice(0, 5).map(([genre, count]) => (
                    <span key={genre} className="pill">{genre} ({count})</span>
                  ))}
                </div>
              </div>
            )}
          </div>
        ) : (
          <p className="text-muted">Add some favorites to see your stats!</p>
        )}
      </section>

      {/* Change Email */}
      <section className="section-card" style={{ marginBottom: "1.5rem" }}>
        <h2>Change Email</h2>
        {emailError && <p className="form-error">{emailError}</p>}
        {emailSuccess && <p className="form-success">{emailSuccess}</p>}
        <form className="auth-form" onSubmit={handleEmailUpdate}>
          <label className="range-field">
            New Email
            <input
              className="input"
              type="email"
              value={newEmail}
              onChange={(e) => setNewEmail(e.target.value)}
              required
            />
          </label>
          <label className="range-field">
            Current Password
            <input
              className="input"
              type="password"
              value={emailPassword}
              onChange={(e) => setEmailPassword(e.target.value)}
              required
            />
          </label>
          <button className="btn btn-primary" type="submit" disabled={emailLoading}>
            {emailLoading ? "Updating..." : "Update Email"}
          </button>
        </form>
      </section>

      {/* Change Password */}
      <section className="section-card" style={{ marginBottom: "1.5rem" }}>
        <h2>Change Password</h2>
        {passwordError && <p className="form-error">{passwordError}</p>}
        {passwordSuccess && <p className="form-success">{passwordSuccess}</p>}
        <form className="auth-form" onSubmit={handlePasswordUpdate}>
          <label className="range-field">
            Current Password
            <input
              className="input"
              type="password"
              value={currentPassword}
              onChange={(e) => setCurrentPassword(e.target.value)}
              required
            />
          </label>
          <label className="range-field">
            New Password
            <input
              className="input"
              type="password"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              required
              minLength={8}
            />
          </label>
          <label className="range-field">
            Confirm New Password
            <input
              className="input"
              type="password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              required
            />
          </label>
          <button className="btn btn-primary" type="submit" disabled={passwordLoading}>
            {passwordLoading ? "Updating..." : "Update Password"}
          </button>
        </form>
      </section>

      {/* Delete Account */}
      <section className="section-card">
        <h2>Delete Account</h2>
        <p className="text-muted" style={{ marginBottom: "1rem" }}>
          This action is permanent and cannot be undone.
        </p>
        {!showDeleteConfirm ? (
          <button
            className="btn btn-danger"
            onClick={() => setShowDeleteConfirm(true)}
          >
            Delete My Account
          </button>
        ) : (
          <div>
            {deleteError && <p className="form-error">{deleteError}</p>}
            <label className="range-field">
              Enter your password to confirm
              <input
                className="input"
                type="password"
                value={deletePassword}
                onChange={(e) => setDeletePassword(e.target.value)}
              />
            </label>
            <div style={{ display: "flex", gap: "0.5rem", marginTop: "1rem" }}>
              <button
                className="btn btn-danger"
                onClick={handleDeleteAccount}
                disabled={deleteLoading || !deletePassword}
              >
                {deleteLoading ? "Deleting..." : "Confirm Delete"}
              </button>
              <button
                className="btn btn-secondary"
                onClick={() => {
                  setShowDeleteConfirm(false);
                  setDeletePassword("");
                  setDeleteError("");
                }}
              >
                Cancel
              </button>
            </div>
          </div>
        )}
      </section>
    </div>
  );
}
