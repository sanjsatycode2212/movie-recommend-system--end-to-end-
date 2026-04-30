# import streamlit as st
# import pickle
# import pandas as pd
# import numpy as np

# # Page config
# st.set_page_config(
#     page_title="MovieMagic 🎬",
#     page_icon="🎥",
#     layout="centered",
#     initial_sidebar_state="collapsed"
# )

# # Load saved files
# @st.cache_data
# def load_data():
#     movies = pickle.load(open('movies.pkl', 'rb'))
#     similarity = pickle.load(open('similarity.pkl', 'rb'))
#     return movies, similarity

# movies, similarity = load_data()

# # Recommendation function
# def recommend(movie):
#     try:
#         # Case-insensitive + partial match
#         matches = movies[movies['title'].str.lower().str.contains(movie.lower())]
        
#         if matches.empty:
#             return ["Movie not found 😢"]
                        
#         # First matching movie
#         movie_index = matches.index[0]
#         distances = similarity[movie_index]
#         movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]
        
#         recommended_movies = []
#         for i in movies_list:
#             recommended_movies.append(movies.iloc[i[0]].title)
        
#         return recommended_movies
    
#     except:
#         return ["Error occurred 😢"]

# # Custom CSS
# st.markdown("""
# <style>
#     .main-header {
#         font-size: 4rem !important;
#         background: linear-gradient(45deg, #ff6b6b, #4ecdc4, #45b7d1);
#         -webkit-background-clip: text;
#         -webkit-text-fill-color: transparent;
#         background-clip: text;
#         text-align: center;
#         margin-bottom: 1rem !important;
#     }
#     .sub-header {
#         font-size: 1.3rem !important;
#         color: #666;
#         text-align: center;
#         margin-bottom: 2rem !important;
#     }
#     .movie-card {
#         background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
#         padding: 1.5rem;
#         border-radius: 15px;
#         margin: 1rem 0;
#         color: white;
#         font-size: 1.2rem;
#         font-weight: 600;
#         box-shadow: 0 10px 30px rgba(240,147,251,0.4);
#         transition: all 0.3s ease;
#     }
#     .error-card {
#         background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
#         padding: 1.5rem;
#         border-radius: 15px;
#         margin: 1rem 0;
#         color: #c44569;
#         font-weight: 600;
#         text-align: center;
#     }
# </style>
# """, unsafe_allow_html=True)

# # Header
# st.markdown('<h1 class="main-header">🎥 MovieMagic</h1>', unsafe_allow_html=True)
# st.markdown('<p class="sub-header">Discover amazing movies just like your favorites! ✨</p>', unsafe_allow_html=True)

# # Search box
# with st.form("movie_form"):
#     col1, col2 = st.columns([4, 1])
#     with col1:
#         movie_input = st.text_input(
#             "🔍 Enter your favorite movie...",
#             placeholder="e.g., Inception, Avengers, etc."
#         )
#     with col2:
#         submitted = st.form_submit_button(
#             "🎬 Recommend", 
#             use_container_width=True,
#             type="primary"
#         )

# # Recommendations
# if submitted and movie_input:
#     with st.spinner('Finding similar movies... 🎞️'):
#         recommendations = recommend(movie_input)
    
#     st.markdown("## ⭐ Top Recommendations")
    
#     if recommendations[0] == "Movie not found 😢" or recommendations[0] == "Error occurred 😢":
#         st.markdown(f'<div class="error-card">{recommendations[0]}</div>', unsafe_allow_html=True)
#     else:
#         for movie in recommendations:
#             st.markdown(f'<div class="movie-card">🎬 {movie}</div>', unsafe_allow_html=True)

# # Footer
# st.markdown("---")
# st.markdown("*Powered by Streamlit & Content-Based Filtering* 💫")

# # Sidebar info
# with st.sidebar:
#     st.header("ℹ️ About")
#     st.write("**MovieMagic** uses cosine similarity to recommend movies based on your favorite movie!")
#     st.write("**Dataset:** 5000+ movies")
#     st.write("**Try movies like:** Inception, Avengers, Titanic, etc.")
import streamlit as st
import pickle
import pandas as pd
import numpy as np
import requests
from io import BytesIO
from PIL import Image

# ---------- Page config ----------
st.set_page_config(
    page_title="MovieMagic 🎬",
    page_icon="🎥",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ---------- Load data ----------
@st.cache_data
def load_data():
    movies = pickle.load(open('movies.pkl', 'rb'))
    similarity = pickle.load(open('similarity.pkl', 'rb'))
    return movies, similarity

movies, similarity = load_data()

# ---------- OMDb API settings ----------
OMDB_API_KEY = "5a380d67"   # Your active key
OMDB_POSTER_URL = "https://img.omdbapi.com/"
OMDB_BASE_URL = "https://www.omdbapi.com/"

# Cache for posters in session state
if "poster_cache" not in st.session_state:
    st.session_state.poster_cache = {}

def fetch_poster(imdb_id=None, title=None, year=None):
    """Fetch poster image from OMDb API using IMDb ID (preferred) or title."""
    # Check cache first
    cache_key = imdb_id if imdb_id else title
    if cache_key in st.session_state.poster_cache:
        return st.session_state.poster_cache[cache_key]
    
    try:
        if imdb_id:
            # Fast path: using IMDb ID
            url = f"{OMDB_POSTER_URL}?apikey={OMDB_API_KEY}&i={imdb_id}"
        else:
            # Fallback: search by title (slower, might get wrong movie)
            params = {
                "apikey": OMDB_API_KEY,
                "t": title,
                "type": "movie"
            }
            if year:
                params["y"] = year
            info_url = f"{OMDB_BASE_URL}?apikey={OMDB_API_KEY}&t={title}"
            response = requests.get(info_url)
            if response.status_code == 200:
                data = response.json()
                if data.get("Response") == "True":
                    poster_url = data.get("Poster")
                    if poster_url and poster_url != "N/A":
                        img_response = requests.get(poster_url)
                        if img_response.status_code == 200:
                            image = Image.open(BytesIO(img_response.content))
                            st.session_state.poster_cache[cache_key] = image
                            return image
            return None
        
        # For IMDb ID path
        response = requests.get(url)
        if response.status_code == 200:
            image = Image.open(BytesIO(response.content))
            st.session_state.poster_cache[cache_key] = image
            return image
        else:
            return None
    except Exception as e:
        st.error(f"Poster error: {str(e)}")
        return None

# ---------- Recommendation function (modified to return IMDb IDs) ----------
def recommend(movie):
    try:
        # Case-insensitive partial match
        matches = movies[movies['title'].str.lower().str.contains(movie.lower())]
        
        if matches.empty:
            return [], ["Movie not found 😢"]
        
        # First matching movie
        movie_index = matches.index[0]
        distances = similarity[movie_index]
        movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]
        
        recommended_movies = []
        recommended_ids = []
        for i in movies_list:
            title = movies.iloc[i[0]].title
            recommended_movies.append(title)
            # Try to get IMDb ID if available
            if 'imdb_id' in movies.columns:
                imdb_id = movies.iloc[i[0]].get('imdb_id', None)
                recommended_ids.append(imdb_id)
            else:
                recommended_ids.append(None)
        
        return recommended_movies, recommended_ids
    
    except Exception as e:
        return [], ["Error occurred 😢"]

# ---------- Custom CSS (unchanged) ----------
st.markdown("""
<style>
    .main-header {
        font-size: 4rem !important;
        background: linear-gradient(45deg, #ff6b6b, #4ecdc4, #45b7d1);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        margin-bottom: 1rem !important;
    }
    .sub-header {
        font-size: 1.3rem !important;
        color: #666;
        text-align: center;
        margin-bottom: 2rem !important;
    }
    .movie-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 1rem;
        border-radius: 15px;
        margin: 1rem 0;
        color: white;
        font-size: 1.2rem;
        font-weight: 600;
        box-shadow: 0 10px 30px rgba(240,147,251,0.4);
        transition: all 0.3s ease;
        display: flex;
        align-items: center;
        gap: 1rem;
    }
    .movie-card img {
        border-radius: 10px;
        width: 60px;
        height: auto;
        object-fit: cover;
    }
    .error-card {
        background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        color: #c44569;
        font-weight: 600;
        text-align: center;
    }
    .poster-container {
        text-align: center;
        margin-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# ---------- Header ----------
st.markdown('<h1 class="main-header">🎥 MovieMagic</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Discover amazing movies just like your favorites! ✨</p>', unsafe_allow_html=True)

# ---------- Search form ----------
with st.form("movie_form"):
    col1, col2 = st.columns([4, 1])
    with col1:
        movie_input = st.text_input(
            "🔍 Enter your favorite movie...",
            placeholder="e.g., Inception, Avengers, etc."
        )
    with col2:
        submitted = st.form_submit_button(
            "🎬 Recommend", 
            use_container_width=True,
            type="primary"
        )

# ---------- Display recommendations ----------
if submitted and movie_input:
    with st.spinner('Finding similar movies... 🎞️'):
        rec_titles, rec_ids = recommend(movie_input)
    
    if rec_titles and rec_titles[0] in ["Movie not found 😢", "Error occurred 😢"]:
        st.markdown(f'<div class="error-card">{rec_titles[0]}</div>', unsafe_allow_html=True)
    else:
        st.markdown("## ⭐ Top Recommendations")
        
        # Display each movie with its poster
        for title, imdb_id in zip(rec_titles, rec_ids):
            # Fetch poster
            poster_img = fetch_poster(imdb_id=imdb_id, title=title)
            
            # Create two columns: poster (small) + movie name
            col_a, col_b = st.columns([1, 5])
            with col_a:
                if poster_img:
                    st.image(poster_img, width=80)
                else:
                    st.markdown("🎬")  # fallback icon
            with col_b:
                st.markdown(f'<div class="movie-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); margin:0; padding:1rem;">{title}</div>', unsafe_allow_html=True)
        
        # Optional: show full-size poster for the first recommendation? No, keep clean.

# ---------- Footer ----------
st.markdown("---")
st.markdown("*Powered by Streamlit & Content-Based Filtering* 💫")

# ---------- Sidebar info ----------
with st.sidebar:
    st.header("ℹ️ About")
    st.write("**MovieMagic** uses cosine similarity to recommend movies based on your favorite movie!")
    st.write("**Dataset:** 5000+ movies")
    st.write("**Posters:** via OMDb API")
    st.write("**Try movies like:** Inception, Avengers, Titanic, etc.")