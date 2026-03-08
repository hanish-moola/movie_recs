import { memo, useMemo } from "react";
import { useMovies } from "../api/hooks";
import MovieCard from "./MovieCard";
import { MovieFilters } from "../types";

function seededShuffle<T>(arr: T[], seed: number): T[] {
  const shuffled = [...arr];
  let s = seed;
  for (let i = shuffled.length - 1; i > 0; i--) {
    s = (s * 1664525 + 1013904223) & 0xffffffff;
    const j = ((s >>> 0) % (i + 1));
    [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
  }
  return shuffled;
}

type Props = {
  title: string;
  filters?: MovieFilters;
  offset?: number;
};

function RecommendationZone({ title, filters, offset = 0 }: Props) {
  const { data, isLoading } = useMovies(filters, offset, 8);

  const dailySeed = useMemo(() => {
    return Math.floor(Date.now() / (1000 * 60 * 60 * 24));
  }, []);

  const movies = useMemo(() => {
    if (!data?.items) return [];
    return seededShuffle(data.items, dailySeed + title.length);
  }, [data?.items, dailySeed, title.length]);

  return (
    <section className="recommendation-zone">
      <h2 className="zone-title">{title}</h2>
      <div className="zone-scroll">
        {isLoading
          ? Array.from({ length: 4 }).map((_, i) => (
              <div key={i} className="zone-card-wrapper">
                <div className="skeleton-card zone-skeleton" />
              </div>
            ))
          : movies.map((movie) => (
              <div key={movie.id} className="zone-card-wrapper">
                <MovieCard movie={movie} />
              </div>
            ))}
      </div>
    </section>
  );
}

export default memo(RecommendationZone);
