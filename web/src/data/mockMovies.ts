import { MovieDetail } from "../types";

export const mockMovies: MovieDetail[] = [
  {
    id: "1001",
    title: "The City Between Tides",
    overview: "A cartographer unravels a century-old mystery that shifts with the tide.",
    genres: ["Drama", "Mystery"],
    releaseYear: 2022,
    rating: 7.8,
    language: "en",
    languageName: "English",
    popularity: 82.1,
    tagline: "Maps can lie. Currents do not.",
    runtime: 124,
    cast: [
      { name: "Ava Lin", role: "Talia Wren" },
      { name: "Marcus Vale", role: "Jonah Reed" }
    ],
    crew: [
      { name: "Noor Sato", role: "Director" },
      { name: "Rafael Pike", role: "Composer" }
    ],
    recommendations: [
      { movieId: "1002", reason: "Shared moody tone", score: 0.82 },
      { movieId: "1003", reason: "Mystery-driven plot", score: 0.74 }
    ]
  },
  {
    id: "1002",
    title: "Static on the Lake",
    overview: "An investigative podcaster follows a signal that predicts future events.",
    genres: ["Thriller", "Sci-Fi"],
    releaseYear: 2021,
    rating: 8.1,
    language: "en",
    languageName: "English",
    popularity: 76.4,
    tagline: "The signal knows who you are.",
    runtime: 109,
    cast: [
      { name: "Juno Park", role: "Mara" },
      { name: "Elias Holt", role: "Agent Cale" }
    ],
    crew: [{ name: "Lina Moreau", role: "Director" }],
    recommendations: [
      { movieId: "1001", reason: "Atmospheric tension", score: 0.79 },
      { movieId: "1004", reason: "Investigative pacing", score: 0.72 }
    ]
  },
  {
    id: "1003",
    title: "Midnight Orchard",
    overview: "A chef returns to her hometown to rebuild a legacy orchard.",
    genres: ["Romance", "Drama"],
    releaseYear: 2020,
    rating: 7.2,
    language: "en",
    languageName: "English",
    popularity: 65.2,
    tagline: "Some harvests bloom after dark.",
    runtime: 112,
    cast: [
      { name: "Sage Kim", role: "Lena" },
      { name: "Theo Cruz", role: "Miles" }
    ],
    crew: [{ name: "Priya Noor", role: "Director" }],
    recommendations: [
      { movieId: "1001", reason: "Emotional arc", score: 0.68 }
    ]
  },
  {
    id: "1004",
    title: "Signal Divide",
    overview: "Two rival engineers race to restore power to a fractured megacity.",
    genres: ["Action", "Sci-Fi"],
    releaseYear: 2023,
    rating: 7.9,
    language: "en",
    languageName: "English",
    popularity: 88.5,
    tagline: "Rebuild the grid or lose the city.",
    runtime: 118,
    cast: [
      { name: "Noah Idris", role: "Kale" },
      { name: "Mira Sol", role: "Imani" }
    ],
    crew: [{ name: "Kenji Oaks", role: "Director" }],
    recommendations: [
      { movieId: "1002", reason: "High stakes energy", score: 0.76 }
    ]
  },
  {
    id: "1005",
    title: "The Quiet Archive",
    overview: "An archivist discovers a hidden room of unheard recordings.",
    genres: ["Documentary"],
    releaseYear: 2019,
    rating: 7.4,
    language: "en",
    languageName: "English",
    popularity: 54.3,
    tagline: "Every tape has a memory.",
    runtime: 94,
    cast: [{ name: "Elena Frost", role: "Narrator" }],
    crew: [{ name: "Marco Liu", role: "Director" }],
    recommendations: [
      { movieId: "1003", reason: "Character-driven storytelling", score: 0.62 }
    ]
  }
];
