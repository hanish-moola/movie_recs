import { useState, useEffect } from "react";
import { Link, useParams } from "react-router-dom";
import { useMovie, useRecommendations } from "../api/hooks";
import RecommendationsCarousel from "../components/RecommendationsCarousel";
import RatingWidget from "../components/RatingWidget";
import WatchlistButton from "../components/WatchlistButton";
import CommentForm from "../components/CommentForm";
import CommentList from "../components/CommentList";
import { useAuth } from "../context/AuthContext";
import { useFavorites } from "../context/FavoritesContext";
import { trackEvent } from "../utils/analytics";

export default function MovieDetailPage() {
  const { movieId } = useParams();
  const { isAuthenticated } = useAuth();
  const { isFavorite, toggleFavorite } = useFavorites();
  const { data: movie, isLoading } = useMovie(movieId || "");
  const { data: recs, isLoading: recsLoading } = useRecommendations(
    movieId || "",
    { enabled: isAuthenticated && !!movieId }
  );
  const [commentRefreshKey, setCommentRefreshKey] = useState(0);

  const favorited = movieId ? isFavorite(movieId) : false;

  const handleFavoriteClick = async () => {
    if (!isAuthenticated || !movieId || !movie) return;
    try {
      await toggleFavorite(movieId, movie.title);
      trackEvent({
        name: favorited ? "favorite_remove" : "favorite_add",
        payload: { movieId },
      });
    } catch {
      // Error handled by context
    }
  };

  // Track movie view on mount
  useEffect(() => {
    if (movie && movieId) {
      trackEvent({
        name: "movie_view",
        payload: { movieId, title: movie.title },
      });
    }
  }, [movie, movieId]);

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
            <li>TMDB Rating: {movie.rating?.toFixed(1) ?? "n/a"}</li>
            <li>Language: {movie.languageName ?? movie.language?.toUpperCase() ?? "n/a"}</li>
            {movie.avg_rating !== undefined && movie.avg_rating !== null && (
              <li>
                Community Rating: {movie.avg_rating.toFixed(1)}/10 ({movie.rating_count} ratings)
              </li>
            )}
            {movie.comment_count !== undefined && movie.comment_count > 0 && (
              <li>{movie.comment_count} comments</li>
            )}
          </ul>
        </div>
      </div>

      <div className="detail-grid">
        <div className="detail-card">
          <h3>Your Rating</h3>
          <RatingWidget movieId={movieId} />
        </div>
        <div className="detail-card">
          <h3>Actions</h3>
          <div className="action-buttons">
            <WatchlistButton movieId={movieId} />
            {isAuthenticated ? (
              <button
                className={`btn ${favorited ? "btn-danger" : "btn-primary"}`}
                onClick={handleFavoriteClick}
              >
                {favorited ? "Remove from Favorites" : "Add to Favorites"}
              </button>
            ) : (
              <Link to="/login" className="btn btn-primary">
                Sign in to Save
              </Link>
            )}
          </div>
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

      <div className="detail-card comments-section">
        <h3>Comments</h3>
        <CommentForm
          movieId={movieId}
          onCommentAdded={() => setCommentRefreshKey((k) => k + 1)}
        />
        <CommentList movieId={movieId} refreshKey={commentRefreshKey} />
      </div>

      {isAuthenticated && (recsLoading || (recs && recs.length > 0)) && (
        <>
          <div className="section-header">
            <h3>Recommendations</h3>
            <div className="card-meta">Based on tone, genre, and engagement signals.</div>
          </div>
          <RecommendationsCarousel
            recommendations={recs ?? []}
            isLoading={recsLoading}
          />
        </>
      )}
    </section>
  );
}
