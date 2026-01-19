import { useEffect, useMemo, useState } from "react";
import { useMovies } from "../api/hooks";
import { mockMovies } from "../data/mockMovies";
import MovieCard from "../components/MovieCard";
import LoadingGrid from "../components/LoadingGrid";
import { MovieFilters } from "../types";
import { trackEvent } from "../utils/analytics";

const PAGE_SIZE = 9;

export default function BrowsePage() {
  const [query, setQuery] = useState("");
  const [genre, setGenre] = useState("All");
  const [language, setLanguage] = useState("All");
  const [minRating, setMinRating] = useState(0);
  const [minYear, setMinYear] = useState(1990);
  const [maxYear, setMaxYear] = useState(2024);
  const [page, setPage] = useState(0);

  const genres = useMemo(() => {
    const all = mockMovies.flatMap((movie) => movie.genres);
    return ["All", ...Array.from(new Set(all)).sort()];
  }, []);

  const languages = useMemo(() => {
    const all = mockMovies.map((movie) => movie.language || "unknown");
    return ["All", ...Array.from(new Set(all)).sort()];
  }, []);

  const filters: MovieFilters = {
    query: query.trim() || undefined,
    genre: genre === "All" ? undefined : genre,
    minRating: minRating > 0 ? minRating : undefined,
    minYear,
    maxYear,
    language: language === "All" ? undefined : language
  };

  useEffect(() => {
    setPage(0);
  }, [query, genre, language, minRating, minYear, maxYear]);

  const { data, isLoading } = useMovies(filters, page * PAGE_SIZE, PAGE_SIZE);

  const total = data?.total ?? 0;
  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));

  return (
    <section className="section-card">
      <div className="section-header">
        <div>
          <h2>Browse Movies</h2>
          <p className="card-meta">Search, filter, and save recommendations.</p>
        </div>
        <div className="pill">{total} results</div>
      </div>

      <div className="filters">
        <input
          className="input"
          placeholder="Search titles, genres, or keywords"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
        />
        <select className="input" value={genre} onChange={(event) => setGenre(event.target.value)}>
          {genres.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>
        <select
          className="input"
          value={language}
          onChange={(event) => setLanguage(event.target.value)}
        >
          {languages.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>
        <div className="range-fields">
          <label className="range-field">
            Min year
            <input
              className="input"
              type="number"
              value={minYear}
              onChange={(event) => setMinYear(Number(event.target.value))}
            />
          </label>
          <label className="range-field">
            Max year
            <input
              className="input"
              type="number"
              value={maxYear}
              onChange={(event) => setMaxYear(Number(event.target.value))}
            />
          </label>
        </div>
        <label className="range-field">
          Min rating
          <input
            className="input"
            type="number"
            step="0.5"
            value={minRating}
            onChange={(event) => setMinRating(Number(event.target.value))}
          />
        </label>
      </div>

      {isLoading && <LoadingGrid />}

      {!isLoading && data?.items.length === 0 && (
        <div className="card">No movies match the current filters.</div>
      )}

      <div className="grid">
        {data?.items.map((movie) => (
          <MovieCard key={movie.id} movie={movie} />
        ))}
      </div>

      <div className="pagination">
        <button
          className="btn btn-secondary"
          onClick={() => {
            setPage((prev) => Math.max(0, prev - 1));
            trackEvent({ name: "browse_prev_page", payload: { page } });
          }}
          disabled={page === 0}
        >
          Previous
        </button>
        <div className="card-meta">
          Page {page + 1} of {totalPages}
        </div>
        <button
          className="btn btn-secondary"
          onClick={() => {
            setPage((prev) => Math.min(totalPages - 1, prev + 1));
            trackEvent({ name: "browse_next_page", payload: { page } });
          }}
          disabled={page >= totalPages - 1}
        >
          Next
        </button>
      </div>
    </section>
  );
}
