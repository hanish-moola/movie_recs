import { Link } from "react-router-dom";
import { Movie } from "../types";

interface RecommendationsCarouselProps {
  recommendations: Movie[];
  isLoading: boolean;
}

export default function RecommendationsCarousel({
  recommendations,
  isLoading,
}: RecommendationsCarouselProps) {
  if (isLoading) {
    return (
      <div className="carousel-container">
        <div className="carousel-scroll">
          {[...Array(4)].map((_, i) => (
            <div key={i} className="carousel-card skeleton-card" />
          ))}
        </div>
      </div>
    );
  }

  if (!recommendations || recommendations.length === 0) {
    return null;
  }

  return (
    <div className="carousel-container">
      <div className="carousel-scroll">
        {recommendations.map((movie) => (
          <Link
            key={movie.id}
            to={`/movies/${movie.id}`}
            className="carousel-card"
          >
            <div className="carousel-card-content">
              <div className="carousel-card-title">{movie.title}</div>
              <div className="carousel-card-meta">
                {movie.releaseYear ?? "Year n/a"} ·{" "}
                {movie.rating?.toFixed(1) ?? "n/a"}
              </div>
              <div className="carousel-card-genres">
                {movie.genres.slice(0, 2).map((genre) => (
                  <span key={genre} className="carousel-pill">
                    {genre}
                  </span>
                ))}
              </div>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}
