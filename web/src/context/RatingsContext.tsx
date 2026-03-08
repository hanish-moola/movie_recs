import {
  createContext,
  useContext,
  useState,
  useEffect,
  useCallback,
  PropsWithChildren,
} from "react";
import {
  getRatingIds,
  addRating as apiAddRating,
  deleteRating as apiDeleteRating,
} from "../api/ratings";
import { useAuth } from "./AuthContext";

type RatingsContextType = {
  ratings: Map<string, number>;
  isLoading: boolean;
  getRating: (movieId: string) => number | undefined;
  setRating: (movieId: string, rating: number) => Promise<void>;
  removeRating: (movieId: string) => Promise<void>;
};

const RatingsContext = createContext<RatingsContextType | null>(null);

export function RatingsProvider({ children }: PropsWithChildren) {
  const { isAuthenticated } = useAuth();
  const [ratings, setRatings] = useState<Map<string, number>>(new Map());
  const [isLoading, setIsLoading] = useState(false);

  // Load ratings when authenticated
  useEffect(() => {
    if (!isAuthenticated) {
      setRatings(new Map());
      return;
    }

    const loadRatings = async () => {
      setIsLoading(true);
      try {
        const ratingIds = await getRatingIds();
        setRatings(new Map(Object.entries(ratingIds)));
      } catch {
        // Silently fail - user may have just logged out
      } finally {
        setIsLoading(false);
      }
    };

    loadRatings();
  }, [isAuthenticated]);

  const getRating = useCallback(
    (movieId: string) => ratings.get(movieId),
    [ratings]
  );

  const setRating = useCallback(async (movieId: string, rating: number) => {
    let previousRating: number | undefined;

    // Optimistic update - capture previous value in updater
    setRatings((prev) => {
      previousRating = prev.get(movieId);
      return new Map(prev).set(movieId, rating);
    });

    try {
      await apiAddRating(movieId, rating);
    } catch (error) {
      // Rollback on failure
      setRatings((prev) => {
        const next = new Map(prev);
        if (previousRating !== undefined) {
          next.set(movieId, previousRating);
        } else {
          next.delete(movieId);
        }
        return next;
      });
      throw error;
    }
  }, []);

  const removeRating = useCallback(async (movieId: string) => {
    let previousRating: number | undefined;

    // Optimistic update - capture previous value in updater
    setRatings((prev) => {
      previousRating = prev.get(movieId);
      const next = new Map(prev);
      next.delete(movieId);
      return next;
    });

    try {
      await apiDeleteRating(movieId);
    } catch (error) {
      // Rollback on failure
      if (previousRating !== undefined) {
        const rollbackValue = previousRating;
        setRatings((prev) => new Map(prev).set(movieId, rollbackValue));
      }
      throw error;
    }
  }, []);

  return (
    <RatingsContext.Provider
      value={{
        ratings,
        isLoading,
        getRating,
        setRating,
        removeRating,
      }}
    >
      {children}
    </RatingsContext.Provider>
  );
}

export function useRatings() {
  const context = useContext(RatingsContext);
  if (!context) {
    throw new Error("useRatings must be used within RatingsProvider");
  }
  return context;
}
