import { useMemo, useState } from "react";
import MovieCard from "./MovieCard";
import { RecommendationZone } from "../types";
import { downvoteRecommendation } from "../api/movies";
import RecommendationSeedSelect from "./RecommendationSeedSelect";

const renderFallback = (zone: RecommendationZone) => {
  if (!zone.fallback) return null;
  if (zone.reason === "cold_start") {
    return "Add a few favorites or ratings to personalize this zone.";
  }
  if (zone.reason === "no_embeddings") {
    return "We’re still building embeddings for this title.";
  }
  if (zone.reason === "no_genres") {
    return "We’ll personalize once we learn your taste.";
  }
  return "Personalization is warming up.";
};

export default function HomeRecommendations({
  zones,
  isLoading,
  seedMovieId,
  onSeedChange,
}: {
  zones: RecommendationZone[];
  isLoading: boolean;
  seedMovieId: string | null;
  onSeedChange: (value: string | null) => void;
}) {
  const [hiddenIds, setHiddenIds] = useState<Set<string>>(new Set());
  const [pendingIds, setPendingIds] = useState<Set<string>>(new Set());

  const visibleZones = useMemo(() => {
    if (!hiddenIds.size) return zones;
    return zones
      .map((zone) => ({
        ...zone,
        items: zone.items.filter((movie) => !hiddenIds.has(movie.id)),
      }))
      .filter((zone) => zone.items.length > 0);
  }, [zones, hiddenIds]);

  const handleDownvote = async (movieId: string) => {
    if (pendingIds.has(movieId)) return;
    setPendingIds((prev) => new Set(prev).add(movieId));
    try {
      await downvoteRecommendation(movieId);
      setHiddenIds((prev) => new Set(prev).add(movieId));
    } finally {
      setPendingIds((prev) => {
        const next = new Set(prev);
        next.delete(movieId);
        return next;
      });
    }
  };
  if (isLoading) {
    return (
      <section className="recommendation-zone">
        <h2 className="zone-title">Personalized For You</h2>
        <div className="zone-scroll">
          {Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="zone-card-wrapper">
              <div className="skeleton-card zone-skeleton" />
            </div>
          ))}
        </div>
      </section>
    );
  }

  if (!zones.length) {
    return null;
  }

  return (
    <>
      {visibleZones.map((zone) => (
        <section key={zone.zone_id} className="recommendation-zone">
          <div className="zone-header">
            <h2 className="zone-title">{zone.zone_title}</h2>
            {zone.fallback ? (
              <p className="zone-subtitle">{renderFallback(zone)}</p>
            ) : null}
          </div>
          {zone.zone_id === "because_you_liked" ? (
            <RecommendationSeedSelect
              value={seedMovieId}
              onChange={onSeedChange}
            />
          ) : null}
          <div className="zone-scroll">
            {zone.items.map((movie) => (
              <div key={movie.id} className="zone-card-wrapper">
                <MovieCard movie={movie} />
                <div className="zone-feedback">
                  <button
                    className="zone-action"
                    type="button"
                    onClick={() => handleDownvote(movie.id)}
                    disabled={pendingIds.has(movie.id)}
                  >
                    {pendingIds.has(movie.id) ? "Saving..." : "Not for me"}
                  </button>
                </div>
                {movie.reasons?.length ? (
                  <div className="zone-reasons">
                    {movie.reasons.map((reason, idx) => (
                      <span key={idx} className="reason-chip">
                        {reason}
                      </span>
                    ))}
                  </div>
                ) : null}
              </div>
            ))}
          </div>
        </section>
      ))}
    </>
  );
}
