CREATE TABLE IF NOT EXISTS user_recommendation_feedback (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    movie_id VARCHAR(50) REFERENCES movies(id) ON DELETE CASCADE,
    feedback_type VARCHAR(20) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, movie_id, feedback_type)
);

CREATE INDEX IF NOT EXISTS idx_user_recommendation_feedback_user
    ON user_recommendation_feedback(user_id);
CREATE INDEX IF NOT EXISTS idx_user_recommendation_feedback_movie
    ON user_recommendation_feedback(movie_id);
