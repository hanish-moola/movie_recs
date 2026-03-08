import {
  createContext,
  useContext,
  useState,
  useEffect,
  useCallback,
  useRef,
  PropsWithChildren,
} from "react";
import {
  getFavoriteIds,
  addFavorite as apiAddFavorite,
  removeFavorite as apiRemoveFavorite,
} from "../api/favorites";
import { useAuth } from "./AuthContext";

type FavoritesContextType = {
  favoriteIds: Set<string>;
  isLoading: boolean;
  isFavorite: (movieId: string) => boolean;
  addFavorite: (movieId: string, movieTitle?: string) => Promise<void>;
  removeFavorite: (movieId: string) => Promise<void>;
  toggleFavorite: (movieId: string, movieTitle?: string) => Promise<void>;
};

const FavoritesContext = createContext<FavoritesContextType | null>(null);

export function FavoritesProvider({ children }: PropsWithChildren) {
  const { isAuthenticated } = useAuth();
  const [favoriteIds, setFavoriteIds] = useState<Set<string>>(new Set());
  const [isLoading, setIsLoading] = useState(false);

  // Ref to access current state in stable callbacks
  const favoriteIdsRef = useRef(favoriteIds);
  favoriteIdsRef.current = favoriteIds;

  // Load favorites when authenticated
  useEffect(() => {
    if (!isAuthenticated) {
      setFavoriteIds(new Set());
      return;
    }

    const loadFavorites = async () => {
      setIsLoading(true);
      try {
        const ids = await getFavoriteIds();
        setFavoriteIds(new Set(ids));
      } catch {
        // Silently fail - user may have just logged out
      } finally {
        setIsLoading(false);
      }
    };

    loadFavorites();
  }, [isAuthenticated]);

  const isFavorite = useCallback(
    (movieId: string) => favoriteIds.has(movieId),
    [favoriteIds]
  );

  const addFavorite = useCallback(async (movieId: string, movieTitle?: string) => {
    // Optimistic update
    setFavoriteIds((prev) => new Set([...prev, movieId]));

    try {
      await apiAddFavorite(movieId, movieTitle);
    } catch (error) {
      // Rollback on failure
      setFavoriteIds((prev) => {
        const next = new Set(prev);
        next.delete(movieId);
        return next;
      });
      throw error;
    }
  }, []);

  const removeFavorite = useCallback(async (movieId: string) => {
    // Optimistic update
    setFavoriteIds((prev) => {
      const next = new Set(prev);
      next.delete(movieId);
      return next;
    });

    try {
      await apiRemoveFavorite(movieId);
    } catch (error) {
      // Rollback on failure
      setFavoriteIds((prev) => new Set([...prev, movieId]));
      throw error;
    }
  }, []);

  const toggleFavorite = useCallback(
    async (movieId: string, movieTitle?: string) => {
      if (favoriteIdsRef.current.has(movieId)) {
        await removeFavorite(movieId);
      } else {
        await addFavorite(movieId, movieTitle);
      }
    },
    [addFavorite, removeFavorite]
  );

  return (
    <FavoritesContext.Provider
      value={{
        favoriteIds,
        isLoading,
        isFavorite,
        addFavorite,
        removeFavorite,
        toggleFavorite,
      }}
    >
      {children}
    </FavoritesContext.Provider>
  );
}

export function useFavorites() {
  const context = useContext(FavoritesContext);
  if (!context) {
    throw new Error("useFavorites must be used within FavoritesProvider");
  }
  return context;
}
