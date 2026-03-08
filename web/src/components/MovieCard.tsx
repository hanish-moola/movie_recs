import { memo, useCallback } from "react";
import { Link } from "react-router-dom";
import { Movie } from "../types";
import { trackEvent } from "../utils/analytics";
import { useAuth } from "../context/AuthContext";
import { useFavorites } from "../context/FavoritesContext";

const formatGenres = (genres: string[]) => {
  if (!genres.length) {
    return "Unclassified";
  }
  return genres.slice(0, 3).join(" · ");
};

type Props = {
  movie: Movie;
};

function MovieCard({ movie }: Props) {
  const { isAuthenticated } = useAuth();
  const { isFavorite, toggleFavorite } = useFavorites();

  const favorited = isFavorite(movie.id);

  const handleFavoriteClick = useCallback(async () => {
    if (!isAuthenticated) {
      return;
    }
    try {
      await toggleFavorite(movie.id, movie.title);
      trackEvent({
        name: favorited ? "favorite_remove" : "favorite_add",
        payload: { movieId: movie.id },
      });
    } catch {
      // Error handled by context
    }
  }, [favorited, isAuthenticated, movie.id, movie.title, toggleFavorite]);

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
        {isAuthenticated ? (
          <button
            className={`btn ${favorited ? "btn-danger" : "btn-primary"}`}
            onClick={handleFavoriteClick}
          >
            {favorited ? "Remove" : "Save"}
          </button>
        ) : (
          <Link to="/login" className="btn btn-primary">
            Sign in to Save
          </Link>
        )}
      </div>
    </article>
  );
}

export default memo(MovieCard);
