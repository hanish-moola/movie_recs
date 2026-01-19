export default function HomePage() {
  return (
    <section className="section-card hero">
      <div>
        <h1>Find the films that match your mood.</h1>
        <p>
          Explore a curated experience that blends rich metadata with smart recommendations.
          Browse the catalog, dig into details, and save the stories you love.
        </p>
        <div className="hero-actions">
          <button className="btn btn-primary">Start Browsing</button>
          <button className="btn btn-secondary">See How It Works</button>
        </div>
      </div>
      <div className="grid">
        {[
          "Personalized picks",
          "Smart filters",
          "Confidence signals",
          "Favorites hub"
        ].map((item) => (
          <div key={item} className="card">
            <div className="card-title">{item}</div>
            <div className="card-meta">Designed to keep you in the flow.</div>
          </div>
        ))}
      </div>
    </section>
  );
}
