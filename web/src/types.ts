export type Movie = {
  id: string;
  title: string;
  overview: string;
  genres: string[];
  releaseYear?: number;
  rating?: number;
  language?: string;
  languageName?: string;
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
  // User-specific fields (only when authenticated)
  user_rating?: number | null;
  in_watchlist?: boolean;
  // Aggregate stats
  avg_rating?: number | null;
  rating_count?: number;
  comment_count?: number;
};

export type MovieFilters = {
  query?: string;
  genre?: string;
  minYear?: number;
  maxYear?: number;
  minRating?: number;
  language?: string;
};

export type Language = {
  code: string;
  name: string;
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

// Rating types
export type Rating = {
  id: number;
  movie_id: string;
  rating: number;
  created_at: string;
  updated_at: string;
};

export type RatingListResponse = {
  items: Rating[];
  total: number;
};

// Watchlist types
export type WatchlistItem = {
  id: number;
  movie_id: string;
  added_at: string;
};

export type WatchlistListResponse = {
  items: WatchlistItem[];
  total: number;
};

// Comment types
export type Comment = {
  id: number;
  movie_id: string;
  user_id: number;
  username: string;
  text: string;
  is_public: boolean;
  created_at: string;
  updated_at: string;
};

export type CommentListResponse = {
  items: Comment[];
  total: number;
};

// Recommendation zones
export type RecommendationZoneItem = Movie & {
  reasons: string[];
  score?: number;
};

export type RecommendationZoneSeed =
  | { type: "movie"; id: string; title: string }
  | { type: "genres"; values: string[] };

export type RecommendationZone = {
  zone_id: string;
  zone_title: string;
  seed: RecommendationZoneSeed | null;
  items: RecommendationZoneItem[];
  fallback: boolean;
  reason?: string | null;
};

export type RecommendationZonesResponse = {
  zones: RecommendationZone[];
  generated_at: string;
};
