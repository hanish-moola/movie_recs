import { Link } from "react-router-dom";
import { useMovies } from "../api/hooks";
import MovieCard from "../components/MovieCard";

export default function HomePage() {
  const { data, isLoading } = useMovies(undefined, 0, 4);

  return (
    <section className="section-card hero">
      <div>
        <h1>Find the films that match your mood.</h1>
        <p>
          Explore a curated experience that blends rich metadata with smart recommendations.
          Browse the catalog, dig into details, and save the stories you love.
        </p>
        <div className="hero-actions">
          <Link className="btn btn-primary" to="/browse">
            Start Browsing
          </Link>
          <button className="btn btn-secondary">See How It Works</button>
        </div>
      </div>
      <div className="grid">
        {isLoading && <div className="card">Loading picks...</div>}
        {data?.items.map((movie) => (
          <MovieCard key={movie.id} movie={movie} />
        ))}
      </div>
    </section>
  );
}
