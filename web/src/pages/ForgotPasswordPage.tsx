import { useState, FormEvent } from "react";
import { Link } from "react-router-dom";
import { requestPasswordReset } from "../api/auth";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [isSubmitted, setIsSubmitted] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    setIsLoading(true);

    try {
      await requestPasswordReset(email);
      setIsSubmitted(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Request failed");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <section className="section-card animate-in">
      <div className="section-header">
        <div>
          <h2>Reset Password</h2>
          <p className="card-meta">Enter your email to receive a reset link.</p>
        </div>
      </div>

      {isSubmitted ? (
        <div className="auth-form">
          <p style={{ marginBottom: "1rem" }}>
            If an account exists with this email, a reset link has been generated.
            Check the server console for the link.
          </p>
          <Link to="/login" className="btn btn-primary">
            Back to Login
          </Link>
        </div>
      ) : (
        <>
          {error && <p className="form-error">{error}</p>}

          <form className="auth-form" onSubmit={handleSubmit}>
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
            <button className="btn btn-primary" type="submit" disabled={isLoading}>
              {isLoading ? "Sending..." : "Send Reset Link"}
            </button>
          </form>

          <p style={{ marginTop: "1rem", textAlign: "center" }}>
            <Link to="/login" className="link">
              Back to Login
            </Link>
          </p>
        </>
      )}
    </section>
  );
}
