import { useQuery } from "@tanstack/react-query";
import {
  getGenres,
  getLanguages,
  getMovieById,
  getMovies,
  getRecommendations,
  getHomeRecommendations,
} from "./movies";
import { MovieFilters } from "../types";

export const useMovies = (filters?: MovieFilters, offset = 0, limit = 12) => {
  return useQuery({
    queryKey: ["movies", filters, offset, limit],
    queryFn: () => getMovies(filters, offset, limit)
  });
};

export const useMovie = (movieId: string) => {
  return useQuery({
    queryKey: ["movie", movieId],
    queryFn: () => getMovieById(movieId)
  });
};

export const useRecommendations = (
  movieId: string,
  options?: { enabled?: boolean }
) => {
  return useQuery({
    queryKey: ["recommendations", movieId],
    queryFn: () => getRecommendations(movieId),
    enabled: options?.enabled ?? true,
  });
};

export const useGenres = () => {
  return useQuery({
    queryKey: ["genres"],
    queryFn: getGenres,
    staleTime: 1000 * 60 * 60 // Cache for 1 hour
  });
};

export const useLanguages = () => {
  return useQuery({
    queryKey: ["languages"],
    queryFn: getLanguages,
    staleTime: 1000 * 60 * 60 // Cache for 1 hour
  });
};

export const useHomeRecommendations = (
  limitPerZone = 8,
  enabled = true,
  seedMovieId?: string | null
) => {
  return useQuery({
    queryKey: ["recommendations", "home", limitPerZone, seedMovieId ?? "auto"],
    queryFn: () => getHomeRecommendations(limitPerZone, seedMovieId ?? undefined),
    enabled,
  });
};
