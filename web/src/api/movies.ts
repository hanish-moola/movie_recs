import { mockMovies } from "../data/mockMovies";
import { Language, Movie, MovieDetail, MovieFilters } from "../types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL as string | undefined;

type MovieListResponse = {
  items: Movie[];
  total: number;
};

const normalizeMovie = (movie: MovieDetail): Movie => ({
  id: movie.id,
  title: movie.title,
  overview: movie.overview,
  genres: movie.genres,
  releaseYear: movie.releaseYear,
  rating: movie.rating,
  language: movie.language,
  popularity: movie.popularity,
  posterUrl: movie.posterUrl
});

const applyFilters = (movies: MovieDetail[], filters?: MovieFilters): MovieDetail[] => {
  if (!filters) {
    return movies;
  }

  return movies.filter((movie) => {
    if (filters.query) {
      const query = filters.query.toLowerCase();
      const inTitle = movie.title.toLowerCase().includes(query);
      const inOverview = movie.overview.toLowerCase().includes(query);
      const inGenres = movie.genres.some((genre) => genre.toLowerCase().includes(query));
      if (!inTitle && !inOverview && !inGenres) {
        return false;
      }
    }

    if (filters.genre && !movie.genres.includes(filters.genre)) {
      return false;
    }

    if (filters.minYear && movie.releaseYear && movie.releaseYear < filters.minYear) {
      return false;
    }

    if (filters.maxYear && movie.releaseYear && movie.releaseYear > filters.maxYear) {
      return false;
    }

    if (filters.minRating && movie.rating && movie.rating < filters.minRating) {
      return false;
    }

    if (filters.language && movie.language !== filters.language) {
      return false;
    }

    return true;
  });
};

const fetchJson = async <T,>(path: string): Promise<T> => {
  const response = await fetch(`${API_BASE_URL}${path}`);
  if (!response.ok) {
    throw new Error(`Request failed (${response.status})`);
  }
  return (await response.json()) as T;
};

export const getMovies = async (
  filters?: MovieFilters,
  offset = 0,
  limit = 12
): Promise<MovieListResponse> => {
  if (!API_BASE_URL) {
    const filtered = applyFilters(mockMovies, filters);
    const paged = filtered.slice(offset, offset + limit);
    return {
      items: paged.map(normalizeMovie),
      total: filtered.length
    };
  }

  // Build query params
  const params = new URLSearchParams();
  params.set("offset", offset.toString());
  params.set("limit", limit.toString());
  if (filters?.query) params.set("query", filters.query);
  if (filters?.genre) params.set("genre", filters.genre);
  if (filters?.minYear) params.set("minYear", filters.minYear.toString());
  if (filters?.maxYear) params.set("maxYear", filters.maxYear.toString());
  if (filters?.minRating) params.set("minRating", filters.minRating.toString());
  if (filters?.language) params.set("language", filters.language);

  return fetchJson<MovieListResponse>(`/movies?${params.toString()}`);
};

export const getMovieById = async (movieId: string): Promise<MovieDetail> => {
  if (!API_BASE_URL) {
    const movie = mockMovies.find((item) => item.id === movieId);
    if (!movie) {
      throw new Error("Movie not found");
    }
    return movie;
  }

  return fetchJson<MovieDetail>(`/movies/${movieId}`);
};

export const getRecommendations = async (movieId: string): Promise<Movie[]> => {
  if (!API_BASE_URL) {
    const detail = await getMovieById(movieId);
    return detail.recommendations
      .map((rec) => mockMovies.find((item) => item.id === rec.movieId))
      .filter(Boolean)
      .map((movie) => normalizeMovie(movie!));
  }

  return fetchJson<Movie[]>(`/movies/${movieId}/recommendations`);
};

export const getGenres = async (): Promise<string[]> => {
  if (!API_BASE_URL) {
    const all = mockMovies.flatMap((movie) => movie.genres);
    return Array.from(new Set(all)).sort();
  }

  return fetchJson<string[]>("/movies/genres");
};

export const getLanguages = async (): Promise<Language[]> => {
  if (!API_BASE_URL) {
    const all = mockMovies.map((movie) => movie.language).filter(Boolean) as string[];
    const unique = Array.from(new Set(all)).sort();
    return unique.map((code) => ({ code, name: code }));
  }

  return fetchJson<Language[]>("/movies/languages");
};
