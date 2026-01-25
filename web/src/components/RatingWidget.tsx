import { useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useRatings } from "../context/RatingsContext";
import { trackEvent } from "../utils/analytics";

interface RatingWidgetProps {
  movieId: string;
  onRatingChange?: (rating: number | null) => void;
}

export default function RatingWidget({
  movieId,
  onRatingChange,
}: RatingWidgetProps) {
  const { isAuthenticated } = useAuth();
  const { getRating, setRating, removeRating } = useRatings();
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [hoveredRating, setHoveredRating] = useState<number | null>(null);

  const currentRating = getRating(movieId);
  const displayRating = hoveredRating ?? currentRating;

  const handleRatingClick = async (rating: number) => {
    if (!isAuthenticated || isSubmitting) return;

    setIsSubmitting(true);
    try {
      if (currentRating === rating) {
        // Click same rating to remove it
        await removeRating(movieId);
        trackEvent({ name: "rating_remove", payload: { movieId } });
        onRatingChange?.(null);
      } else {
        const isUpdate = currentRating !== undefined;
        await setRating(movieId, rating);
        trackEvent({
          name: isUpdate ? "rating_update" : "rating_add",
          payload: {
            movieId,
            rating,
            ...(isUpdate && { oldRating: currentRating }),
          },
        });
        onRatingChange?.(rating);
      }
    } catch (error) {
      console.error("Failed to update rating:", error);
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!isAuthenticated) {
    return (
      <div className="rating-widget">
        <Link to="/login" className="link">
          Sign in to rate this movie
        </Link>
      </div>
    );
  }

  return (
    <div className="rating-widget">
      <div className="rating-label">
        {currentRating ? `Your rating: ${currentRating}/10` : "Rate this movie"}
      </div>
      <div
        className="rating-buttons"
        onMouseLeave={() => setHoveredRating(null)}
      >
        {Array.from({ length: 10 }, (_, i) => i + 1).map((rating) => (
          <button
            key={rating}
            className={`rating-button ${
              displayRating && rating <= displayRating ? "active" : ""
            } ${currentRating === rating ? "selected" : ""}`}
            onClick={() => handleRatingClick(rating)}
            onMouseEnter={() => setHoveredRating(rating)}
            disabled={isSubmitting}
            title={`Rate ${rating}/10${currentRating === rating ? " (click to remove)" : ""}`}
          >
            {rating}
          </button>
        ))}
      </div>
      {currentRating && (
        <button
          className="rating-clear"
          onClick={() => handleRatingClick(currentRating)}
          disabled={isSubmitting}
        >
          Clear rating
        </button>
      )}
    </div>
  );
}
