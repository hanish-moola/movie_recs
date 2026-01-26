import { Comment, CommentListResponse } from "../types";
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

// Public endpoint - no auth required for public comments
export const getMovieComments = async (
  movieId: string,
  isPublic: boolean = true
): Promise<CommentListResponse> => {
  if (!API_BASE_URL) {
    throw new Error("API_BASE_URL not configured");
  }

  const params = new URLSearchParams({
    movie_id: movieId,
    is_public: String(isPublic),
  });

  const response = await fetch(`${API_BASE_URL}/comments?${params}`);

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || `Request failed (${response.status})`);
  }

  return response.json() as Promise<CommentListResponse>;
};

export const createComment = async (
  movieId: string,
  text: string,
  isPublic: boolean = true
): Promise<Comment> => {
  return fetchWithAuth<Comment>("/comments", {
    method: "POST",
    body: JSON.stringify({ movie_id: movieId, text, is_public: isPublic }),
  });
};

export const updateComment = async (
  commentId: number,
  text?: string,
  isPublic?: boolean
): Promise<Comment> => {
  return fetchWithAuth<Comment>(`/comments/${commentId}`, {
    method: "PUT",
    body: JSON.stringify({ text, is_public: isPublic }),
  });
};

export const deleteComment = async (commentId: number): Promise<void> => {
  return fetchWithAuth<void>(`/comments/${commentId}`, {
    method: "DELETE",
  });
};

export const getMyComments = async (): Promise<CommentListResponse> => {
  return fetchWithAuth<CommentListResponse>("/comments/mine");
};
