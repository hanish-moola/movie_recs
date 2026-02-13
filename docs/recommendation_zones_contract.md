# Recommendation Zones API Contract (v1)

This contract defines the API payload for home recommendation zones so frontend and backend can work in parallel.

## Endpoint

`GET /recommendations/home`

Query params:
- `limit_per_zone` (optional, default 8)

Auth:
- Required (uses current user context)

## Response Schema (JSON)

```json
{
  "zones": [
    {
      "zone_id": "because_you_liked",
      "zone_title": "Because You Liked",
      "seed": {
        "type": "movie",
        "id": "123",
        "title": "Inception"
      },
      "items": [
        {
          "id": "456",
          "title": "Interstellar",
          "posterUrl": "https://...",
          "genres": ["Science Fiction", "Adventure"],
          "rating": 8.3,
          "releaseYear": 2014,
          "reasons": [
            "Similar themes to Inception",
            "High similarity in description embeddings"
          ],
          "score": 0.87
        }
      ],
      "fallback": false,
      "reason": null
    },
    {
      "zone_id": "hidden_gems",
      "zone_title": "Hidden Gems",
      "seed": {
        "type": "genres",
        "values": ["Drama", "Thriller"]
      },
      "items": [
        {
          "id": "999",
          "title": "The Invitation",
          "posterUrl": "https://...",
          "genres": ["Thriller"],
          "rating": 7.2,
          "releaseYear": 2015,
          "reasons": [
            "Hidden gem in your favorite genre: Thriller",
            "Low popularity, strong ratings"
          ],
          "score": 0.63
        }
      ],
      "fallback": false,
      "reason": null
    }
  ],
  "generated_at": "2026-02-12T10:30:00Z"
}
```

## Field Notes
- `zone_id`: stable identifier for analytics and UI.
- `zone_title`: user-facing string.
- `seed`: explains why the zone exists and helps debugging.
- `items[].reasons[]`: short, user-facing reasons.
- `items[].score`: optional internal score (can be hidden in UI).
- `fallback`: true when personalized data is missing.
- `reason`: machine-readable fallback reason (`"cold_start"`, `"no_embeddings"`, `"no_genres"`).

## De‑duplication Rules
- Backend must avoid returning the same movie in multiple zones.
- If necessary, fill the later zone with more items rather than duplicate.

## Error Handling
- If the user is unauthenticated, return 401.
- If data is missing, return a valid response with `fallback=true` for that zone.

