import { useEffect, useMemo, useState } from "react";
import { getFavorites } from "../api/favorites";
import { Favorite } from "../types";

export default function RecommendationSeedSelect({
  value,
  onChange,
}: {
  value: string | null;
  onChange: (value: string | null) => void;
}) {
  const [favorites, setFavorites] = useState<Favorite[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let active = true;
    const load = async () => {
      try {
        const data = await getFavorites();
        if (!active) return;
        setFavorites(data.items);
      } catch {
        if (!active) return;
        setFavorites([]);
      } finally {
        if (active) setIsLoading(false);
      }
    };
    load();
    return () => {
      active = false;
    };
  }, []);

  const options = useMemo(
    () => favorites.map((fav) => ({ id: fav.movie_id, title: fav.movie_title })),
    [favorites]
  );

  if (isLoading) {
    return <div className="seed-picker">Loading your favorites…</div>;
  }

  if (!options.length) {
    return (
      <div className="seed-picker seed-empty">
        Add favorites to choose a seed for “Because You Liked.”
      </div>
    );
  }

  return (
    <label className="seed-picker">
      <span className="seed-label">Because you liked</span>
      <select
        className="seed-select"
        value={value ?? ""}
        onChange={(event) =>
          onChange(event.target.value ? event.target.value : null)
        }
      >
        <option value="">Auto (last favorite or high rating)</option>
        {options.map((option) => (
          <option key={option.id} value={option.id}>
            {option.title}
          </option>
        ))}
      </select>
    </label>
  );
}
