import { Rating, RatingListResponse } from "../types";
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

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
};

export const addRating = async (
  movieId: string,
  rating: number
): Promise<Rating> => {
  return fetchWithAuth<Rating>("/ratings", {
    method: "POST",
    body: JSON.stringify({ movie_id: movieId, rating }),
  });
};

export const deleteRating = async (movieId: string): Promise<void> => {
  return fetchWithAuth<void>(`/ratings/${movieId}`, {
    method: "DELETE",
  });
};

export const getUserRatings = async (): Promise<RatingListResponse> => {
  return fetchWithAuth<RatingListResponse>("/ratings");
};

export const getRatingIds = async (): Promise<Record<string, number>> => {
  return fetchWithAuth<Record<string, number>>("/ratings/ids");
};

export const getRating = async (movieId: string): Promise<Rating> => {
  return fetchWithAuth<Rating>(`/ratings/${movieId}`);
};
