export default function BrowsePage() {
  return (
    <section className="section-card">
      <h2>Browse Movies</h2>
      <p className="card-meta">
        Search and filter will land here. This screen will feature filters, pagination, and
        quick actions.
      </p>
      <div className="grid">
        {[1, 2, 3, 4, 5, 6].map((item) => (
          <div key={item} className="card">
            <div className="card-title">Movie Placeholder {item}</div>
            <div className="card-meta">Genres · Rating · Year</div>
          </div>
        ))}
      </div>
    </section>
  );
}
