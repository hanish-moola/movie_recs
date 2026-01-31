import { User, AuthResponse } from "../types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL as string | undefined;

const TOKEN_KEY = "auth_token";

export const getStoredToken = (): string | null => {
  return localStorage.getItem(TOKEN_KEY);
};

export const setStoredToken = (token: string): void => {
  localStorage.setItem(TOKEN_KEY, token);
};

export const clearStoredToken = (): void => {
  localStorage.removeItem(TOKEN_KEY);
};

const fetchWithAuth = async <T>(
  path: string,
  options: RequestInit = {}
): Promise<T> => {
  if (!API_BASE_URL) {
    throw new Error("API_BASE_URL not configured");
  }

  const token = getStoredToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  };

  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || `Request failed (${response.status})`);
  }

  return response.json() as Promise<T>;
};

export const signup = async (
  username: string,
  email: string,
  password: string
): Promise<User> => {
  return fetchWithAuth<User>("/auth/signup", {
    method: "POST",
    body: JSON.stringify({ username, email, password }),
  });
};

export const login = async (
  usernameOrEmail: string,
  password: string
): Promise<{ user: User; token: string }> => {
  const authResponse = await fetchWithAuth<AuthResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify({
      username_or_email: usernameOrEmail,
      password,
    }),
  });

  setStoredToken(authResponse.access_token);

  // Get user info
  const user = await getMe();
  return { user, token: authResponse.access_token };
};

export const getMe = async (): Promise<User> => {
  return fetchWithAuth<User>("/auth/me");
};

export const logout = (): void => {
  clearStoredToken();
};

export const requestPasswordReset = async (email: string): Promise<void> => {
  await fetchWithAuth<{ message: string }>("/auth/forgot-password", {
    method: "POST",
    body: JSON.stringify({ email }),
  });
};

export const resetPassword = async (
  token: string,
  newPassword: string
): Promise<void> => {
  await fetchWithAuth<{ message: string }>("/auth/reset-password", {
    method: "POST",
    body: JSON.stringify({ token, new_password: newPassword }),
  });
};
