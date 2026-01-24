import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { getFavorites } from "../api/favorites";
import { Favorite } from "../types";
import MovieCard from "../components/MovieCard";
import LoadingGrid from "../components/LoadingGrid";

export default function FavoritesPage() {
  const [favorites, setFavorites] = useState<Favorite[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState("");

  useEffect(() => {
    const loadFavorites = async () => {
      try {
        const response = await getFavorites();
        setFavorites(response.items);
      } catch {
        // Error handled silently
      } finally {
        setIsLoading(false);
      }
    };

    loadFavorites();
  }, []);

  // Filter favorites by search
  const filteredFavorites = searchQuery
    ? favorites.filter((fav) => {
        const query = searchQuery.toLowerCase();
        const inTitle = fav.movie_title.toLowerCase().includes(query);
        const inMovieTitle = fav.movie?.title.toLowerCase().includes(query);
        const inOverview = fav.movie?.overview.toLowerCase().includes(query);
        const inGenres = fav.movie?.genres.some((g) =>
          g.toLowerCase().includes(query)
        );
        return inTitle || inMovieTitle || inOverview || inGenres;
      })
    : favorites;

  if (isLoading) {
    return (
      <section className="section-card animate-in">
        <div className="section-header">
          <div>
            <h2>Favorites</h2>
            <p className="card-meta">Loading your saved titles...</p>
          </div>
        </div>
        <LoadingGrid />
      </section>
    );
  }

  return (
    <section className="section-card animate-in">
      <div className="section-header">
        <div>
          <h2>Favorites</h2>
          <p className="card-meta">Your saved titles.</p>
        </div>
        <div className="pill">{favorites.length} saved</div>
      </div>

      {favorites.length === 0 ? (
        <div className="card">
          <p>You haven't saved any favorites yet.</p>
          <Link to="/browse" className="btn btn-primary" style={{ marginTop: "1rem", display: "inline-block" }}>
            Browse Movies
          </Link>
        </div>
      ) : (
        <>
          <div className="filters">
            <input
              className="input"
              type="text"
              placeholder="Search favorites..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>

          {filteredFavorites.length === 0 ? (
            <div className="card">
              <p>No favorites match your search.</p>
            </div>
          ) : (
            <div className="grid">
              {filteredFavorites.map((fav) =>
                fav.movie ? (
                  <MovieCard key={fav.movie_id} movie={fav.movie} />
                ) : (
                  <div key={fav.movie_id} className="movie-card">
                    <div className="movie-title">{fav.movie_title}</div>
                    <p className="card-meta">Movie details unavailable</p>
                  </div>
                )
              )}
            </div>
          )}
        </>
      )}
    </section>
  );
}
