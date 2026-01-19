import { Link } from "react-router-dom";
import { Movie } from "../types";
import { trackEvent } from "../utils/analytics";

const formatGenres = (genres: string[]) => {
  if (!genres.length) {
    return "Unclassified";
  }
  return genres.slice(0, 3).join(" · ");
};

export default function MovieCard({ movie }: { movie: Movie }) {
  return (
    <article className="movie-card animate-in">
      <div>
        <div className="movie-title">{movie.title}</div>
        <div className="movie-meta">{formatGenres(movie.genres)}</div>
      </div>
      <div className="movie-meta">
        {movie.releaseYear ? `${movie.releaseYear}` : "Year n/a"} ·
        {movie.rating ? ` ${movie.rating.toFixed(1)} / 10` : " Rating n/a"}
      </div>
      <p className="movie-overview">{movie.overview}</p>
      <div className="movie-actions">
        <Link className="btn btn-secondary" to={`/movies/${movie.id}`}>
          View Details
        </Link>
        <button
          className="btn btn-primary"
          onClick={() => trackEvent({ name: "favorite_add", payload: { movieId: movie.id } })}
        >
          Save
        </button>
      </div>
    </article>
  );
}
