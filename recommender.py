import streamlit as st
import pickle
import numpy as np

st.set_page_config(page_title="BookVerse AI", layout="wide")

# 1. Enhanced CSS for High-Visibility White Text
st.markdown("""
    <style>
    /* Main Background */
    .stApp { background-color: #0f172a; }
    
    /* 1. Make 'BookVerse' Title White */
    h1, h2, h3, .stTitle {
        color: #ffffff !important;
    }

    /* 2. Make 'Trending' and 'Recommend' Tab Text White */
    button[data-baseweb="tab"] div p {
        color: #ffffff !important;
        font-size: 18px !important;
        font-weight: 600 !important;
    }
    
    /* Active Tab highlight */
    button[aria-selected="true"] {
        border-bottom-color: #3b82f6 !important;
    }

    /* Card Styling */
    .book-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 15px;
        height: 420px;
        display: flex;
        flex-direction: column;
        align-items: center;
        text-align: center;
        margin-bottom: 20px;
    }
    .book-card img {
        height: 180px;
        width: auto;
        border-radius: 5px;
        margin-bottom: 12px;
    }
    .book-title {
        color: #ffffff; /* Book title in white */
        font-size: 15px;
        font-weight: 700;
        min-height: 36px;
        max-height: 36px;
        overflow: hidden;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        margin-bottom: 8px;
    }
    .author-name {
        color: #cbd5e1; /* Light gray for author for contrast */
        font-size: 13px;
        margin-bottom: auto;
    }
    .badge {
        background: #3b82f6;
        color: white;
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 12px;
        font-weight: bold;
    }

    /* Search Container Styling */
    .search-container {
        background: #1e293b;
        padding: 25px;
        border-radius: 15px;
        margin-bottom: 30px;
        border: 1px solid #334155;
    }
    </style>
    """, unsafe_allow_html=True)

# 2. Data Loading
@st.cache_data
def load_data():
    popular_df = pickle.load(open('popular.pkl', 'rb'))
    pt = pickle.load(open('pt.pkl', 'rb'))
    books = pickle.load(open('books.pkl', 'rb'))
    similarity_scores = pickle.load(open('similarity_scores.pkl', 'rb'))
    return popular_df, pt, books, similarity_scores

popular_df, pt, books, similarity_scores = load_data()

# 3. App Layout
st.title("📚 BookVerse")

tab1, tab2 = st.tabs(["🔥 Trending", "✨ Recommend"])

with tab1:
    num_cols = 4
    for i in range(0, 40, num_cols):
        cols = st.columns(num_cols)
        for j in range(num_cols):
            if i + j < len(popular_df):
                row = popular_df.iloc[i + j]
                with cols[j]:
                    st.markdown(f"""
                        <div class="book-card">
                            <img src="{row['Image-URL-M']}">
                            <div class="book-title">{row['Book-Title']}</div>
                            <div class="author-name">{row['Book-Author']}</div>
                            <div class="badge">⭐ {round(row['avg_rating'], 1)}</div>
                        </div>
                        """, unsafe_allow_html=True)

with tab2:
    st.markdown('<div class="search-container">', unsafe_allow_html=True)
    # Using a 3:1 ratio for better organization
    c1, c2 = st.columns([3, 1]) 
    
    with c1:
        user_input = st.selectbox("Choose a book:", pt.index, label_visibility="collapsed")
    with c2:
        btn = st.button("Suggest Recommendations", use_container_width=True, type="primary")
    st.markdown('</div>', unsafe_allow_html=True)

    if btn:
        idx = np.where(pt.index == user_input)[0][0]
        distances = similarity_scores[idx]
        similar_items = sorted(list(enumerate(distances)), key=lambda x: x[1], reverse=True)[1:9]
        
        for i in range(0, len(similar_items), 4):
            cols = st.columns(4)
            for j in range(4):
                if i + j < len(similar_items):
                    # Fixed indexing logic
                    book_idx = similar_items[i + j][0]
                    book_title = pt.index[book_idx]
                    temp_df = books[books['Book-Title'] == book_title].drop_duplicates('Book-Title')
                    
                    with cols[j]:
                        st.markdown(f"""
                            <div class="book-card">
                                <img src="{temp_df['Image-URL-M'].values[0]}">
                                <div class="book-title">{temp_df['Book-Title'].values[0]}</div>
                                <div class="author-name">{temp_df['Book-Author'].values[0]}</div>
                                <div class="badge">Match</div>
                            </div>
                            """, unsafe_allow_html=True)
