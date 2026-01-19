import { Link, useParams } from "react-router-dom";
import { useMovie, useRecommendations } from "../api/hooks";
import MovieCard from "../components/MovieCard";
import LoadingGrid from "../components/LoadingGrid";

export default function MovieDetailPage() {
  const { movieId } = useParams();
  const { data: movie, isLoading } = useMovie(movieId || "");
  const { data: recs, isLoading: recsLoading } = useRecommendations(movieId || "");

  if (!movieId) {
    return <div className="card">Missing movie id.</div>;
  }

  if (isLoading) {
    return <div className="card">Loading movie detail...</div>;
  }

  if (!movie) {
    return (
      <div className="card">
        Movie not found. <Link to="/browse">Return to browse</Link>.
      </div>
    );
  }

  return (
    <section className="section-card animate-in">
      <div className="detail-header">
        <div>
          <h2>{movie.title}</h2>
          <p className="card-meta">{movie.tagline || "Mood-first storytelling."}</p>
        </div>
        <Link className="btn btn-secondary" to="/browse">
          Back to Browse
        </Link>
      </div>

      <div className="detail-grid">
        <div className="detail-card">
          <h3>Overview</h3>
          <p className="card-meta">{movie.overview}</p>
          <div className="pill-row">
            {movie.genres.map((genre) => (
              <span key={genre} className="pill">
                {genre}
              </span>
            ))}
          </div>
        </div>
        <div className="detail-card">
          <h3>Key Facts</h3>
          <ul className="detail-list">
            <li>Release year: {movie.releaseYear ?? "n/a"}</li>
            <li>Runtime: {movie.runtime ?? "n/a"} mins</li>
            <li>Rating: {movie.rating?.toFixed(1) ?? "n/a"}</li>
            <li>Language: {movie.language?.toUpperCase() ?? "n/a"}</li>
          </ul>
        </div>
      </div>

      <div className="detail-grid">
        <div className="detail-card">
          <h3>Cast</h3>
          <ul className="detail-list">
            {movie.cast.map((member) => (
              <li key={member.name}>
                {member.name} · {member.role}
              </li>
            ))}
          </ul>
        </div>
        <div className="detail-card">
          <h3>Crew</h3>
          <ul className="detail-list">
            {movie.crew.map((member) => (
              <li key={`${member.name}-${member.role}`}>
                {member.name} · {member.role}
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="section-header">
        <h3>Recommendations</h3>
        <div className="card-meta">Based on tone, genre, and engagement signals.</div>
      </div>
      {recsLoading ? (
        <LoadingGrid />
      ) : (
        <div className="grid">
          {recs?.map((rec) => (
            <MovieCard key={rec.id} movie={rec} />
          ))}
        </div>
      )}
    </section>
  );
}
