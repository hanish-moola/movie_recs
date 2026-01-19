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
