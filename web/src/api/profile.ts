import { User } from "../types";
import { getStoredToken } from "./auth";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL as string | undefined;

export type UserStats = {
  total_favorites: number;
  genre_counts: Record<string, number>;
  year_counts: Record<number, number>;
  average_rating: number | null;
  rating_distribution: Record<string, number>;
};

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

export const updateEmail = async (
  newEmail: string,
  password: string
): Promise<User> => {
  return fetchWithAuth<User>("/users/me/email", {
    method: "PUT",
    body: JSON.stringify({ new_email: newEmail, password }),
  });
};

export const updatePassword = async (
  currentPassword: string,
  newPassword: string
): Promise<void> => {
  await fetchWithAuth<{ message: string }>("/users/me/password", {
    method: "PUT",
    body: JSON.stringify({
      current_password: currentPassword,
      new_password: newPassword,
    }),
  });
};

export const deleteAccount = async (password: string): Promise<void> => {
  return fetchWithAuth<void>("/users/me", {
    method: "DELETE",
    body: JSON.stringify({ password }),
  });
};

export const getUserStats = async (): Promise<UserStats> => {
  return fetchWithAuth<UserStats>("/users/me/stats");
};
