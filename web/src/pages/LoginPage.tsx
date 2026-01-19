import { trackEvent } from "../utils/analytics";

export default function LoginPage() {
  return (
    <section className="section-card animate-in">
      <div className="section-header">
        <div>
          <h2>Sign In</h2>
          <p className="card-meta">Access favorites and personalized recs.</p>
        </div>
      </div>
      <form className="auth-form">
        <label className="range-field">
          Email
          <input className="input" type="email" placeholder="you@studio.com" />
        </label>
        <label className="range-field">
          Password
          <input className="input" type="password" placeholder="••••••••" />
        </label>
        <button
          className="btn btn-primary"
          type="button"
          onClick={() => trackEvent({ name: "login_attempt" })}
        >
          Continue
        </button>
      </form>
    </section>
  );
}
