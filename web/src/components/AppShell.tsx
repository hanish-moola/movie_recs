import { PropsWithChildren } from "react";
import { NavLink } from "react-router-dom";

const navItems = [
  { label: "Home", to: "/" },
  { label: "Browse", to: "/browse" },
  { label: "Favorites", to: "/favorites" }
];

export default function AppShell({ children }: PropsWithChildren) {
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
          <NavLink to="/login" className="nav-link nav-link-cta">
            Sign In
          </NavLink>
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
