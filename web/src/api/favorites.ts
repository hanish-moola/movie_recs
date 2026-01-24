import { Favorite, FavoriteListResponse } from "../types";
import { getStoredToken } from "./auth";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL as string | undefined;

const fetchWithAuth = async <T>(
  path: string,
  options: RequestInit = {}
): Promise<T> => {
  if (!API_BASE_URL) {
    throw new Error("API_BASE_URL not configured");
  }

  const token = getStoredToken();
  if (!token) {
    throw new Error("Not authenticated");
  }

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    Authorization: `Bearer ${token}`,
    ...(options.headers as Record<string, string>),
  };

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || `Request failed (${response.status})`);
  }

  // Handle 204 No Content
  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
};

export const getFavorites = async (): Promise<FavoriteListResponse> => {
  return fetchWithAuth<FavoriteListResponse>("/favorites");
};

export const addFavorite = async (
  movieId: string,
  movieTitle?: string
): Promise<Favorite> => {
  return fetchWithAuth<Favorite>("/favorites", {
    method: "POST",
    body: JSON.stringify({ movie_id: movieId, movie_title: movieTitle }),
  });
};

export const removeFavorite = async (movieId: string): Promise<void> => {
  return fetchWithAuth<void>(`/favorites/${movieId}`, {
    method: "DELETE",
  });
};

export const getFavoriteIds = async (): Promise<string[]> => {
  return fetchWithAuth<string[]>("/favorites/ids");
};

export const checkFavorite = async (movieId: string): Promise<boolean> => {
  return fetchWithAuth<boolean>(`/favorites/check/${movieId}`);
};
