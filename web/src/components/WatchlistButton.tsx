import { useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useWatchlist } from "../context/WatchlistContext";
import { trackEvent } from "../utils/analytics";

interface WatchlistButtonProps {
  movieId: string;
  variant?: "icon" | "button";
  className?: string;
}

export default function WatchlistButton({
  movieId,
  variant = "button",
  className = "",
}: WatchlistButtonProps) {
  const { isAuthenticated } = useAuth();
  const { isInWatchlist, toggleWatchlist } = useWatchlist();
  const [isSubmitting, setIsSubmitting] = useState(false);

  const inWatchlist = isInWatchlist(movieId);

  const handleClick = async () => {
    if (!isAuthenticated || isSubmitting) return;

    setIsSubmitting(true);
    try {
      await toggleWatchlist(movieId);
      trackEvent({
        name: inWatchlist ? "watchlist_remove" : "watchlist_add",
        payload: { movieId },
      });
    } catch (error) {
      console.error("Failed to update watchlist:", error);
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!isAuthenticated) {
    if (variant === "icon") {
      return (
        <Link to="/login" className={`watchlist-button icon ${className}`} title="Sign in to add to watchlist">
          <span className="watchlist-icon">&#128337;</span>
        </Link>
      );
    }
    return (
      <Link to="/login" className={`watchlist-button ${className}`}>
        Sign in to add to watchlist
      </Link>
    );
  }

  if (variant === "icon") {
    return (
      <button
        className={`watchlist-button icon ${inWatchlist ? "active" : ""} ${className}`}
        onClick={handleClick}
        disabled={isSubmitting}
        title={inWatchlist ? "Remove from watchlist" : "Add to watchlist"}
      >
        <span className="watchlist-icon">{inWatchlist ? "✓" : "+"}</span>
      </button>
    );
  }

  return (
    <button
      className={`watchlist-button ${inWatchlist ? "active" : ""} ${className}`}
      onClick={handleClick}
      disabled={isSubmitting}
    >
      {isSubmitting
        ? "..."
        : inWatchlist
          ? "Remove from Watchlist"
          : "Add to Watchlist"}
    </button>
  );
}
