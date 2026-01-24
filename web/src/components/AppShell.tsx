import { PropsWithChildren } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const navItems = [
  { label: "Home", to: "/" },
  { label: "Browse", to: "/browse" },
  { label: "Favorites", to: "/favorites" }
];

export default function AppShell({ children }: PropsWithChildren) {
  const { isAuthenticated, user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/");
  };

  return (
    <div className="app-shell">
      <header className="top-bar">
        <div className="brand">
          <span className="brand-mark">MR</span>
          <div>
            <div className="brand-title">Movie Recommender</div>
            <div className="brand-subtitle">Find your next favorite quickly.</div>
          </div>
        </div>
        <nav className="nav-links">
          {navItems.map((item) => (
            <NavLink key={item.to} to={item.to} className="nav-link">
              {item.label}
            </NavLink>
          ))}
          {isAuthenticated ? (
            <>
              <NavLink to="/profile" className="nav-link">
                {user?.username}
              </NavLink>
              <button onClick={handleLogout} className="nav-link nav-link-cta">
                Logout
              </button>
            </>
          ) : (
            <NavLink to="/login" className="nav-link nav-link-cta">
              Sign In
            </NavLink>
          )}
        </nav>
      </header>
      <main className="page-content">{children}</main>
      <footer className="footer">
        <div>Built for discovery, powered by rich metadata.</div>
        <div>Version 0.1</div>
      </footer>
    </div>
  );
}
