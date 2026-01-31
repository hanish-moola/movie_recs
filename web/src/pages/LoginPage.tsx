import { useState, FormEvent } from "react";
import { useNavigate, useLocation, Navigate, Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { trackEvent } from "../utils/analytics";

type AuthTab = "login" | "signup";

export default function LoginPage() {
  const [tab, setTab] = useState<AuthTab>("login");
  const [usernameOrEmail, setUsernameOrEmail] = useState("");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const { login, signup, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  // Redirect if already logged in
  if (isAuthenticated) {
    const from = (location.state as { from?: Location })?.from?.pathname || "/";
    return <Navigate to={from} replace />;
  }

  const handleLogin = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    setIsLoading(true);

    try {
      await login(usernameOrEmail, password);
      trackEvent({ name: "login_success" });
      const from = (location.state as { from?: Location })?.from?.pathname || "/favorites";
      navigate(from, { replace: true });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
      trackEvent({ name: "login_error" });
    } finally {
      setIsLoading(false);
    }
  };

  const handleSignup = async (e: FormEvent) => {
    e.preventDefault();
    setError("");

    // Validation
    if (username.length < 3) {
      setError("Username must be at least 3 characters");
      return;
    }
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

    setIsLoading(true);

    try {
      await signup(username, email, password);
      trackEvent({ name: "signup_success" });
      navigate("/favorites", { replace: true });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Signup failed");
      trackEvent({ name: "signup_error" });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <section className="section-card animate-in">
      <div className="section-header">
        <div>
          <h2>{tab === "login" ? "Sign In" : "Create Account"}</h2>
          <p className="card-meta">Access favorites and personalized recs.</p>
        </div>
      </div>

      <div className="auth-tabs">
        <button
          className={`auth-tab ${tab === "login" ? "active" : ""}`}
          onClick={() => { setTab("login"); setError(""); }}
        >
          Sign In
        </button>
        <button
          className={`auth-tab ${tab === "signup" ? "active" : ""}`}
          onClick={() => { setTab("signup"); setError(""); }}
        >
          Sign Up
        </button>
      </div>

      {error && <p className="form-error">{error}</p>}

      {tab === "login" ? (
        <form className="auth-form" onSubmit={handleLogin}>
          <label className="range-field">
            Username or Email
            <input
              className="input"
              type="text"
              placeholder="you@studio.com"
              value={usernameOrEmail}
              onChange={(e) => setUsernameOrEmail(e.target.value)}
              required
            />
          </label>
          <label className="range-field">
            Password
            <input
              className="input"
              type="password"
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </label>
          <button className="btn btn-primary" type="submit" disabled={isLoading}>
            {isLoading ? "Signing in..." : "Sign In"}
          </button>
          <p style={{ marginTop: "1rem", textAlign: "center" }}>
            <Link to="/forgot-password" className="link">
              Forgot password?
            </Link>
          </p>
        </form>
      ) : (
        <form className="auth-form" onSubmit={handleSignup}>
          <label className="range-field">
            Username
            <input
              className="input"
              type="text"
              placeholder="moviefan"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
              minLength={3}
            />
          </label>
          <label className="range-field">
            Email
            <input
              className="input"
              type="email"
              placeholder="you@studio.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </label>
          <label className="range-field">
            Password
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
              placeholder="••••••••"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              required
            />
          </label>
          <button className="btn btn-primary" type="submit" disabled={isLoading}>
            {isLoading ? "Creating account..." : "Create Account"}
          </button>
        </form>
      )}
    </section>
  );
}
