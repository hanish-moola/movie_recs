import { Link } from "react-router-dom";
import { useMovies } from "../api/hooks";
import MovieCard from "../components/MovieCard";
import LoadingGrid from "../components/LoadingGrid";
import { trackEvent } from "../utils/analytics";

export default function HomePage() {
  const { data, isLoading } = useMovies(undefined, 0, 4);

  return (
    <section className="section-card hero animate-in">
      <div>
        <h1>Find the films that match your mood.</h1>
        <p>
          Explore a curated experience that blends rich metadata with smart recommendations.
          Browse the catalog, dig into details, and save the stories you love.
        </p>
        <div className="hero-actions">
          <Link
            className="btn btn-primary"
            to="/browse"
            onClick={() => trackEvent({ name: "hero_browse_click" })}
          >
            Start Browsing
          </Link>
          <button
            className="btn btn-secondary"
            onClick={() => trackEvent({ name: "hero_how_it_works" })}
          >
            See How It Works
          </button>
        </div>
      </div>
      {isLoading ? (
        <LoadingGrid />
      ) : (
        <div className="grid">
          {data?.items.map((movie) => (
            <MovieCard key={movie.id} movie={movie} />
          ))}
        </div>
      )}
    </section>
  );
}
