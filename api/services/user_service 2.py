"""User profile service"""
from api.database import get_db
from api.services.auth_service import hash_password, verify_password, get_user_by_id
from api.services.favorite_service import get_favorites
from api.services.movie_service import get_movie_by_id


def update_email(user_id: int, new_email: str, password: str) -> bool:
    """Update user email after password verification"""
    user = get_user_by_id(user_id)
    if not user:
        return False

    if not verify_password(password, user['password_hash']):
        return False

    with get_db() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE users SET email = ? WHERE id = ?",
                (new_email, user_id)
            )
            conn.commit()
            return cursor.rowcount > 0
        except Exception:
            return False


def update_password(user_id: int, current_password: str, new_password: str) -> bool:
    """Update user password after verification"""
    user = get_user_by_id(user_id)
    if not user:
        return False

    if not verify_password(current_password, user['password_hash']):
        return False

    new_hash = hash_password(new_password)

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (new_hash, user_id)
        )
        conn.commit()
        return cursor.rowcount > 0


def delete_account(user_id: int, password: str) -> bool:
    """Delete user account after password verification"""
    user = get_user_by_id(user_id)
    if not user:
        return False

    if not verify_password(password, user['password_hash']):
        return False

    with get_db() as conn:
        cursor = conn.cursor()
        # CASCADE will handle favorites and preferences
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        return cursor.rowcount > 0


def get_user_stats(user_id: int) -> dict:
    """Get aggregated stats for user's favorites"""
    favorites = get_favorites(user_id)

    if not favorites:
        return {
            "total_favorites": 0,
            "genre_counts": {},
            "year_counts": {},
            "average_rating": None,
            "rating_distribution": {"0-2": 0, "2-4": 0, "4-6": 0, "6-8": 0, "8-10": 0},
        }

    genre_counts: dict[str, int] = {}
    year_counts: dict[int, int] = {}
    ratings: list[float] = []
    rating_dist = {"0-2": 0, "2-4": 0, "4-6": 0, "6-8": 0, "8-10": 0}

    for fav in favorites:
        movie = fav.get('movie')
        if not movie:
            continue

        # Genre counts
        for genre in movie.genres:
            genre_counts[genre] = genre_counts.get(genre, 0) + 1

        # Year counts
        if movie.releaseYear:
            year_counts[movie.releaseYear] = year_counts.get(movie.releaseYear, 0) + 1

        # Rating stats
        if movie.rating:
            ratings.append(movie.rating)
            if movie.rating < 2:
                rating_dist["0-2"] += 1
            elif movie.rating < 4:
                rating_dist["2-4"] += 1
            elif movie.rating < 6:
                rating_dist["4-6"] += 1
            elif movie.rating < 8:
                rating_dist["6-8"] += 1
            else:
                rating_dist["8-10"] += 1

    avg_rating = sum(ratings) / len(ratings) if ratings else None

    return {
        "total_favorites": len(favorites),
        "genre_counts": dict(sorted(genre_counts.items(), key=lambda x: x[1], reverse=True)[:10]),
        "year_counts": dict(sorted(year_counts.items())),
        "average_rating": round(avg_rating, 2) if avg_rating else None,
        "rating_distribution": rating_dist,
    }
