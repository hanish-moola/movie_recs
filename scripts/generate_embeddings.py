#!/usr/bin/env python3
"""Generate vector embeddings for movies using sentence-transformers."""
import asyncio
import sys
from pathlib import Path

from sentence_transformers import SentenceTransformer
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from api.config import DATABASE_URL

# Batch size for processing
BATCH_SIZE = 100

# Embedding model
MODEL_NAME = "all-MiniLM-L6-v2"


async def generate_embeddings():
    """Generate embeddings for all movies that don't have them yet."""
    print("=" * 60)
    print("Movie Embeddings Generation")
    print("=" * 60)

    # Load the embedding model
    print(f"\nLoading model: {MODEL_NAME}...")
    model = SentenceTransformer(MODEL_NAME)
    print(f"Model loaded. Embedding dimension: {model.get_sentence_embedding_dimension()}")

    # Create async engine and session
    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        try:
            # Get count of movies without embeddings
            count_query = text("""
                SELECT COUNT(*) FROM movies m
                LEFT JOIN movie_embeddings me ON m.id = me.movie_id
                WHERE me.movie_id IS NULL
            """)
            result = await session.execute(count_query)
            total_missing = result.scalar()
            print(f"\nMovies without embeddings: {total_missing}")

            if total_missing == 0:
                print("All movies already have embeddings!")
                return

            # Process in batches
            processed = 0
            offset = 0

            while processed < total_missing:
                # Get batch of movies without embeddings
                batch_query = text("""
                    SELECT m.id, m.title, m.overview, m.tagline
                    FROM movies m
                    LEFT JOIN movie_embeddings me ON m.id = me.movie_id
                    WHERE me.movie_id IS NULL
                    ORDER BY m.id
                    LIMIT :limit OFFSET :offset
                """)
                result = await session.execute(
                    batch_query, {"limit": BATCH_SIZE, "offset": 0}
                )
                movies = result.fetchall()

                if not movies:
                    break

                # Generate embeddings for batch
                texts = []
                movie_ids = []
                for movie in movies:
                    # Combine title, tagline, and overview for embedding
                    text_parts = [movie.title]
                    if movie.tagline:
                        text_parts.append(movie.tagline)
                    if movie.overview:
                        text_parts.append(movie.overview)
                    texts.append(" ".join(text_parts))
                    movie_ids.append(movie.id)

                # Generate embeddings
                embeddings = model.encode(texts, show_progress_bar=False)

                # Insert embeddings into database
                for movie_id, embedding in zip(movie_ids, embeddings):
                    embedding_list = embedding.tolist()
                    await session.execute(
                        text("""
                            INSERT INTO movie_embeddings (movie_id, embedding, embedding_model)
                            VALUES (:movie_id, :embedding, :model)
                            ON CONFLICT (movie_id) DO UPDATE SET
                                embedding = :embedding,
                                embedding_model = :model,
                                created_at = CURRENT_TIMESTAMP
                        """),
                        {
                            "movie_id": movie_id,
                            "embedding": f"[{','.join(map(str, embedding_list))}]",
                            "model": MODEL_NAME,
                        },
                    )

                await session.commit()
                processed += len(movies)
                print(f"  Processed {processed}/{total_missing} movies...")

            print(f"\nEmbedding generation complete! Processed {processed} movies.")

        except Exception as e:
            print(f"\nERROR: {e}")
            await session.rollback()
            raise
        finally:
            await engine.dispose()


def main():
    """Run the embedding generation."""
    asyncio.run(generate_embeddings())


if __name__ == "__main__":
    main()
