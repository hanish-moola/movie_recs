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
  getWatchlistIds,
  addToWatchlist as apiAddToWatchlist,
  removeFromWatchlist as apiRemoveFromWatchlist,
} from "../api/watchlist";
import { useAuth } from "./AuthContext";

type WatchlistContextType = {
  watchlistIds: Set<string>;
  isLoading: boolean;
  isInWatchlist: (movieId: string) => boolean;
  addToWatchlist: (movieId: string) => Promise<void>;
  removeFromWatchlist: (movieId: string) => Promise<void>;
  toggleWatchlist: (movieId: string) => Promise<void>;
};

const WatchlistContext = createContext<WatchlistContextType | null>(null);

export function WatchlistProvider({ children }: PropsWithChildren) {
  const { isAuthenticated } = useAuth();
  const [watchlistIds, setWatchlistIds] = useState<Set<string>>(new Set());
  const [isLoading, setIsLoading] = useState(false);

  // Ref to access current state in stable callbacks
  const watchlistIdsRef = useRef(watchlistIds);
  watchlistIdsRef.current = watchlistIds;

  // Load watchlist when authenticated
  useEffect(() => {
    if (!isAuthenticated) {
      setWatchlistIds(new Set());
      return;
    }

    const loadWatchlist = async () => {
      setIsLoading(true);
      try {
        const ids = await getWatchlistIds();
        setWatchlistIds(new Set(ids));
      } catch {
        // Silently fail - user may have just logged out
      } finally {
        setIsLoading(false);
      }
    };

    loadWatchlist();
  }, [isAuthenticated]);

  const isInWatchlist = useCallback(
    (movieId: string) => watchlistIds.has(movieId),
    [watchlistIds]
  );

  const addToWatchlist = useCallback(async (movieId: string) => {
    // Optimistic update
    setWatchlistIds((prev) => new Set([...prev, movieId]));

    try {
      await apiAddToWatchlist(movieId);
    } catch (error) {
      // Rollback on failure
      setWatchlistIds((prev) => {
        const next = new Set(prev);
        next.delete(movieId);
        return next;
      });
      throw error;
    }
  }, []);

  const removeFromWatchlist = useCallback(async (movieId: string) => {
    // Optimistic update
    setWatchlistIds((prev) => {
      const next = new Set(prev);
      next.delete(movieId);
      return next;
    });

    try {
      await apiRemoveFromWatchlist(movieId);
    } catch (error) {
      // Rollback on failure
      setWatchlistIds((prev) => new Set([...prev, movieId]));
      throw error;
    }
  }, []);

  const toggleWatchlist = useCallback(
    async (movieId: string) => {
      if (watchlistIdsRef.current.has(movieId)) {
        await removeFromWatchlist(movieId);
      } else {
        await addToWatchlist(movieId);
      }
    },
    [addToWatchlist, removeFromWatchlist]
  );

  return (
    <WatchlistContext.Provider
      value={{
        watchlistIds,
        isLoading,
        isInWatchlist,
        addToWatchlist,
        removeFromWatchlist,
        toggleWatchlist,
      }}
    >
      {children}
    </WatchlistContext.Provider>
  );
}

export function useWatchlist() {
  const context = useContext(WatchlistContext);
  if (!context) {
    throw new Error("useWatchlist must be used within WatchlistProvider");
  }
  return context;
}
