import { useState, FormEvent } from "react";
import { useSearchParams, useNavigate, Link } from "react-router-dom";
import { resetPassword } from "../api/auth";

export default function ResetPasswordPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const token = searchParams.get("token");

  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [isSuccess, setIsSuccess] = useState(false);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");

    // Validation
    if (password.length < 8) {
      setError("Password must be at least 8 characters");
      return;
    }
    if (!/[A-Za-z]/.test(password)) {
      setError("Password must contain at least one letter");
      return;
    }
    if (!/[0-9]/.test(password)) {
      setError("Password must contain at least one number");
      return;
    }
    if (password !== confirmPassword) {
      setError("Passwords do not match");
      return;
    }

    if (!token) {
      setError("Invalid reset link");
      return;
    }

    setIsLoading(true);

    try {
      await resetPassword(token, password);
      setIsSuccess(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Reset failed");
    } finally {
      setIsLoading(false);
    }
  };

  if (!token) {
    return (
      <section className="section-card animate-in">
        <div className="section-header">
          <div>
            <h2>Invalid Link</h2>
            <p className="card-meta">This password reset link is invalid.</p>
          </div>
        </div>
        <div className="auth-form">
          <Link to="/forgot-password" className="btn btn-primary">
            Request New Link
          </Link>
        </div>
      </section>
    );
  }

  if (isSuccess) {
    return (
      <section className="section-card animate-in">
        <div className="section-header">
          <div>
            <h2>Password Reset</h2>
            <p className="card-meta">Your password has been reset successfully.</p>
          </div>
        </div>
        <div className="auth-form">
          <button
            className="btn btn-primary"
            onClick={() => navigate("/login")}
          >
            Go to Login
          </button>
        </div>
      </section>
    );
  }

  return (
    <section className="section-card animate-in">
      <div className="section-header">
        <div>
          <h2>Set New Password</h2>
          <p className="card-meta">Enter your new password below.</p>
        </div>
      </div>

      {error && <p className="form-error">{error}</p>}

      <form className="auth-form" onSubmit={handleSubmit}>
        <label className="range-field">
          New Password
          <input
            className="input"
            type="password"
            placeholder="Min 8 chars, letter + number"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            minLength={8}
          />
        </label>
        <label className="range-field">
          Confirm Password
          <input
            className="input"
            type="password"
            placeholder="Confirm your password"
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
            required
          />
        </label>
        <button className="btn btn-primary" type="submit" disabled={isLoading}>
          {isLoading ? "Resetting..." : "Reset Password"}
        </button>
      </form>

      <p style={{ marginTop: "1rem", textAlign: "center" }}>
        <Link to="/login" className="link">
          Back to Login
        </Link>
      </p>
    </section>
  );
}
