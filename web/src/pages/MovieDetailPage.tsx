export default function MovieDetailPage() {
  return (
    <section className="section-card">
      <h2>Movie Detail</h2>
      <p className="card-meta">
        Detailed metadata, cast, and recommendation rationale will be displayed here.
      </p>
      <div className="grid">
        <div className="card">
          <div className="card-title">Overview</div>
          <div className="card-meta">Synopsis and key facts.</div>
        </div>
        <div className="card">
          <div className="card-title">Recommendations</div>
          <div className="card-meta">Similar picks with confidence signals.</div>
        </div>
      </div>
    </section>
  );
}
