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
        <h1>DISCOVER YOUR NEXT OBSESSION.</h1>
        <p>
          Dive into a world of cinema magic. Explore thousands of films,
          uncover hidden gems, and build your ultimate watchlist.
        </p>
        <div className="hero-actions">
          <Link
            className="btn btn-primary"
            to="/browse"
            onClick={() => trackEvent({ name: "hero_browse_click" })}
          >
            Explore Now
          </Link>
          <Link
            className="btn btn-secondary"
            to="/login"
            onClick={() => trackEvent({ name: "hero_how_it_works" })}
          >
            Join Free
          </Link>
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
