import { useQuery } from "@tanstack/react-query";
import { getMovieById, getMovies, getRecommendations } from "./movies";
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

export const useRecommendations = (movieId: string) => {
  return useQuery({
    queryKey: ["recommendations", movieId],
    queryFn: () => getRecommendations(movieId)
  });
};
