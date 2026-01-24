export type Movie = {
  id: string;
  title: string;
  overview: string;
  genres: string[];
  releaseYear?: number;
  rating?: number;
  language?: string;
  popularity?: number;
  posterUrl?: string;
};

export type PersonCredit = {
  name: string;
  role: string;
};

export type Recommendation = {
  movieId: string;
  reason: string;
  score?: number;
};

export type MovieDetail = Movie & {
  tagline?: string;
  runtime?: number;
  cast: PersonCredit[];
  crew: PersonCredit[];
  recommendations: Recommendation[];
};

export type MovieFilters = {
  query?: string;
  genre?: string;
  minYear?: number;
  maxYear?: number;
  minRating?: number;
  language?: string;
};

// Auth types
export type User = {
  id: number;
  username: string;
  email: string;
  created_at: string;
};

export type AuthResponse = {
  access_token: string;
  token_type: string;
};

// Favorites types
export type Favorite = {
  id: number;
  movie_id: string;
  movie_title: string;
  added_at: string;
  movie?: Movie;
};

export type FavoriteListResponse = {
  items: Favorite[];
  total: number;
};
