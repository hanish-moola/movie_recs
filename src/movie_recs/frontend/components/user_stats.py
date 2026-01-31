"""User statistics component"""
import streamlit as st
import pandas as pd
from collections import Counter
from src.movie_recs.frontend.database.favorites import get_favorites


def render_user_statistics(user_id: int):
    """
    Render user statistics charts
    
    Args:
        user_id: User ID
    """
    st.subheader("📊 Your Statistics")
    
    favorites = get_favorites(user_id)
    if not favorites:
        return
    
    # Convert to DataFrame for easier analysis
    df = pd.DataFrame(favorites)
    
    # Favorite genres
    if 'genres' in df.columns:
        all_genres = []
        for genres_str in df['genres'].dropna():
            if genres_str:
                # Split genres (they might be separated by '-' or ',')
                genres = [g.strip() for g in str(genres_str).replace('-', ',').split(',')]
                all_genres.extend(genres)
        
        if all_genres:
            genre_counts = Counter(all_genres)
            top_genres = dict(genre_counts.most_common(10))
            
            st.write("**Favorite Genres**")
            genre_df = pd.DataFrame(list(top_genres.items()), columns=['Genre', 'Count'])
            st.bar_chart(genre_df.set_index('Genre'))
    
    # Favorite years
    if 'release_date' in df.columns:
        df['year'] = pd.to_datetime(df['release_date'], errors='coerce', dayfirst=True).dt.year
        year_counts = df['year'].value_counts().sort_index()
        
        if not year_counts.empty:
            st.write("**Favorite Movies by Release Year**")
            year_df = pd.DataFrame({'Year': year_counts.index, 'Count': year_counts.values})
            st.line_chart(year_df.set_index('Year'))
    
    # Rating distribution
    if 'vote_average' in df.columns:
        ratings = df['vote_average'].dropna()
        if not ratings.empty:
            st.write("**Average Rating of Your Favorites**")
            avg_rating = ratings.mean()
            st.metric("Average Rating", f"{avg_rating:.2f}/10")
            
            # Rating distribution
            rating_bins = [0, 2, 4, 6, 8, 10]
            rating_labels = ['0-2', '2-4', '4-6', '6-8', '8-10']
            df['rating_bin'] = pd.cut(ratings, bins=rating_bins, labels=rating_labels)
            rating_dist = df['rating_bin'].value_counts().sort_index()
            
            if not rating_dist.empty:
                st.write("**Rating Distribution**")
                dist_df = pd.DataFrame({'Rating Range': rating_dist.index, 'Count': rating_dist.values})
                st.bar_chart(dist_df.set_index('Rating Range'))

