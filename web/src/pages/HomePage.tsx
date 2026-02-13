import { Link } from "react-router-dom";
import { useState } from "react";
import { useMovies } from "../api/hooks";
import { useAuth } from "../context/AuthContext";
import MovieCard from "../components/MovieCard";
import LoadingGrid from "../components/LoadingGrid";
import RecommendationZone from "../components/RecommendationZone";
import HomeRecommendations from "../components/HomeRecommendations";
import { useHomeRecommendations } from "../api/hooks";
import { trackEvent } from "../utils/analytics";

const zones = [
  { title: "Trending Now", filters: undefined, offset: 0 },
  { title: "Top Rated", filters: { minRating: 7 }, offset: 0 },
  { title: "Action & Adventure", filters: { genre: "Action" }, offset: 0 },
  { title: "Comedy Picks", filters: { genre: "Comedy" }, offset: 0 },
  { title: "Sci-Fi & Fantasy", filters: { genre: "Science Fiction" }, offset: 0 },
  { title: "Classic Cinema", filters: { maxYear: 2000 }, offset: 0 },
] as const;

export default function HomePage() {
  const { isAuthenticated, user } = useAuth();
  const [seedMovieId, setSeedMovieId] = useState<string | null>(null);
  const homeRecs = useHomeRecommendations(8, isAuthenticated, seedMovieId);
  const { data, isLoading } = useMovies(undefined, 0, 4);

  if (isAuthenticated) {
    return (
      <div className="home-zones animate-in">
        <div>
          <h1 className="home-welcome">
            Welcome back, {user?.username ?? "cinephile"}.
          </h1>
          <p className="home-welcome-sub">
            Here are some picks we think you'll enjoy.
          </p>
        </div>
        <HomeRecommendations
          zones={homeRecs.data?.zones ?? []}
          isLoading={homeRecs.isLoading}
          seedMovieId={seedMovieId}
          onSeedChange={setSeedMovieId}
        />
        {zones.map((zone) => (
          <RecommendationZone
            key={zone.title}
            title={zone.title}
            filters={zone.filters}
            offset={zone.offset}
          />
        ))}
      </div>
    );
  }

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
