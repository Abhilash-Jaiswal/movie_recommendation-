"""
Netflix-style Movie Recommendation System — Streamlit Frontend
================================================================
Consumes the existing FastAPI backend (see server.py) exactly as implemented:

    GET /health
    GET /home?category=&limit=
    GET /tmdb/search?query=&page=
    GET /movie/id/{tmdb_id}
    GET /recommend/genre?tmdb_id=&limit=
    GET /recommend/tfidf?title=&top_n=
    GET /movie/search?query=&tfidf_top_n=&genre_limit=

No new backend endpoints are invented. The backend has no "browse by genre"
route (only "recommend by genre from a selected movie"), so the genre pills
in the UI are shown as disabled/"coming soon" rather than faking data.

Run with:
    streamlit run app.py
"""

import os
import time
from typing import Optional, List, Dict, Any

import requests
import streamlit as st

# =========================================================
# CONFIG
# =========================================================
# NOTE: previously this fell back to "http://localhost:8000" when the
# API_BASE_URL env var wasn't set, which breaks on any deployment (e.g.
# Streamlit Community Cloud) where that env var isn't configured. The
# fallback now points at the actual hosted backend so the app works
# out of the box; set API_BASE_URL as an env var to override it locally
# or point at a different environment.
API_BASE_URL = os.getenv("API_BASE_URL", "https://movie-rec-466x.onrender.com")
REQUEST_TIMEOUT = 20

st.set_page_config(
    page_title="CineVerse — Movie Recommender",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

CATEGORIES = [
    ("popular", "🔥 Popular"),
    ("trending", "📈 Trending"),
    ("top_rated", "⭐ Top Rated"),
    ("upcoming", "🎬 Upcoming"),
    ("now_playing", "🍿 Now Playing"),
]

# These genre pills are shown for visual parity with a streaming UI, but the
# backend only supports genre recommendations *from* a selected movie
# (/recommend/genre?tmdb_id=...), not a genre browse feed. We disable them
# instead of inventing an endpoint.
DISABLED_GENRE_PILLS = [
    "Action", "Comedy", "Drama", "Horror", "Romance",
    "Sci-Fi", "Adventure", "Animation", "Thriller",
]

PLACEHOLDER_POSTER = "https://placehold.co/500x750/141414/e50914?text=No+Poster"


# =========================================================
# CUSTOM CSS — Netflix / IMDb / Letterboxd inspired dark theme
# =========================================================
def inject_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

        html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

        :root {
            --bg-primary: #0a0a0a;
            --bg-secondary: #141414;
            --bg-card: #1a1a1a;
            --accent: #e50914;
            --accent-hover: #f6121d;
            --text-primary: #ffffff;
            --text-secondary: #b3b3b3;
            --gold: #f5c518;
        }

        .stApp {
            background: linear-gradient(180deg, #0a0a0a 0%, #141414 100%);
            color: var(--text-primary);
        }

        #MainMenu, footer, header {visibility: hidden;}

        section[data-testid="stSidebar"] {
            background: #0d0d0d;
            border-right: 1px solid #262626;
        }

        /* ---- Hero ---- */
        .hero-container {
            position: relative;
            width: 100%;
            min-height: 420px;
            border-radius: 18px;
            overflow: hidden;
            margin-bottom: 2rem;
            background-size: cover;
            background-position: center 20%;
            display: flex;
            align-items: flex-end;
            box-shadow: 0 20px 60px rgba(0,0,0,0.6);
        }
        .hero-overlay {
            position: absolute; inset: 0;
            background: linear-gradient(0deg, rgba(10,10,10,0.97) 5%, rgba(10,10,10,0.55) 55%, rgba(10,10,10,0.15) 100%),
                        linear-gradient(90deg, rgba(10,10,10,0.85) 0%, rgba(10,10,10,0.15) 60%);
        }
        .hero-content { position: relative; z-index: 2; padding: 2.5rem 3rem; max-width: 720px; }
        .hero-badge {
            display: inline-block; background: var(--accent); color: white;
            padding: 4px 14px; border-radius: 20px; font-size: 0.75rem;
            font-weight: 700; letter-spacing: 1px; text-transform: uppercase;
            margin-bottom: 14px;
        }
        .hero-title {
            font-size: 3rem; font-weight: 800; margin: 0 0 12px 0;
            text-shadow: 0 4px 20px rgba(0,0,0,0.8); line-height: 1.1;
        }
        .hero-meta { color: var(--gold); font-weight: 600; margin-bottom: 12px; font-size: 0.95rem; }
        .hero-overview {
            color: var(--text-secondary); font-size: 1.02rem; line-height: 1.6;
            max-width: 620px; margin-bottom: 20px;
            display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden;
        }

        /* ---- Section headers ---- */
        .section-title {
            font-size: 1.5rem; font-weight: 700; margin: 1.6rem 0 1rem 0;
            border-left: 4px solid var(--accent); padding-left: 12px;
        }

        /* ---- Movie cards ---- */
        .movie-card {
            background: var(--bg-card);
            border-radius: 14px;
            overflow: hidden;
            transition: transform 0.28s ease, box-shadow 0.28s ease;
            border: 1px solid #262626;
            height: 100%;
        }
        .movie-card:hover {
            transform: translateY(-6px) scale(1.02);
            box-shadow: 0 16px 32px rgba(229,9,20,0.25);
            border-color: var(--accent);
        }
        .movie-poster-wrap { position: relative; width: 100%; aspect-ratio: 2/3; overflow: hidden; }
        .movie-poster { width: 100%; height: 100%; object-fit: cover; display: block; transition: transform 0.4s ease; }
        .movie-card:hover .movie-poster { transform: scale(1.06); }
        .rating-chip {
            position: absolute; top: 8px; right: 8px;
            background: rgba(10,10,10,0.85); color: var(--gold);
            font-weight: 700; font-size: 0.78rem; padding: 3px 9px;
            border-radius: 20px; backdrop-filter: blur(4px);
        }
        .movie-card-body { padding: 12px 14px 16px 14px; }
        .movie-card-title {
            font-weight: 700; font-size: 0.95rem; margin-bottom: 3px;
            white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
        }
        .movie-card-sub { color: var(--text-secondary); font-size: 0.8rem; margin-bottom: 8px; }

        /* ---- Badges / chips ---- */
        .chip {
            display: inline-block; background: #262626; color: var(--text-primary);
            padding: 5px 14px; border-radius: 20px; font-size: 0.82rem;
            margin: 3px 5px 3px 0; border: 1px solid #333;
        }
        .chip-accent { background: rgba(229,9,20,0.15); color: #ff6b6f; border: 1px solid rgba(229,9,20,0.4); }
        .chip-gold { background: rgba(245,197,24,0.12); color: var(--gold); border: 1px solid rgba(245,197,24,0.35); }

        /* ---- Buttons ---- */
        div.stButton > button {
            background: var(--bg-card); color: var(--text-primary);
            border: 1px solid #333; border-radius: 8px; font-weight: 600;
            padding: 0.5rem 1rem; transition: all 0.2s ease; width: 100%;
        }
        div.stButton > button:hover {
            background: var(--accent); border-color: var(--accent); color: white;
            transform: translateY(-1px);
        }
        div.stButton > button:focus { box-shadow: none !important; }

        .primary-cta button {
            background: var(--accent) !important; border-color: var(--accent) !important;
            font-size: 1.05rem !important; padding: 0.75rem 1.5rem !important;
        }
        .primary-cta button:hover { background: var(--accent-hover) !important; }

        .category-active button {
            background: var(--accent) !important; color: white !important;
            border-color: var(--accent) !important;
        }

        .pill-disabled {
            display: inline-block; padding: 6px 16px; margin: 3px;
            border-radius: 20px; background: #1a1a1a; color: #555;
            font-size: 0.82rem; border: 1px dashed #333; cursor: not-allowed;
        }

        .detail-poster img { border-radius: 16px; box-shadow: 0 20px 50px rgba(0,0,0,0.6); }

        .info-table td { padding: 6px 10px; color: var(--text-secondary); font-size: 0.92rem; }
        .info-table td.label { color: var(--text-primary); font-weight: 600; width: 40%; }

        .empty-state {
            text-align: center; padding: 4rem 1rem; color: var(--text-secondary);
        }

        ::-webkit-scrollbar { width: 8px; height: 8px; }
        ::-webkit-scrollbar-track { background: #0a0a0a; }
        ::-webkit-scrollbar-thumb { background: #333; border-radius: 4px; }
        </style>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# API CLIENT (thin wrapper around the existing FastAPI backend)
# =========================================================
SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json",
})

def _get(path: str, params: Optional[dict] = None) -> Optional[Any]:
    """GET helper with graceful error handling — never raises to the UI layer."""
    try:
        r = SESSION.get(f"{API_BASE_URL}{path}", params=params or {}, timeout=REQUEST_TIMEOUT)
        if r.status_code != 200:
            st.session_state["_last_api_error"] = f"{path} → HTTP {r.status_code}: {r.text[:200]}"
            return None
        return r.json()
    except requests.RequestException as e:
        st.session_state["_last_api_error"] = f"{path} → {type(e).__name__}: {e}"
        return None



@st.cache_data(ttl=10, show_spinner=False)
def api_health() -> bool:
    data = _get("/health")
    return bool(data and data.get("status") == "ok")


@st.cache_data(ttl=300, show_spinner=False)
def api_home(category: str, limit: int = 24) -> List[Dict[str, Any]]:
    data = _get("/home", {"category": category, "limit": limit})
    return data or []


@st.cache_data(ttl=120, show_spinner=False)
def api_tmdb_search(query: str, page: int = 1) -> Dict[str, Any]:
    data = _get("/tmdb/search", {"query": query, "page": page})
    return data or {"results": []}


@st.cache_data(ttl=300, show_spinner=False)
def api_movie_details(tmdb_id: int) -> Optional[Dict[str, Any]]:
    return _get(f"/movie/id/{tmdb_id}")


@st.cache_data(ttl=300, show_spinner=False)
def api_recommend_genre(tmdb_id: int, limit: int = 18) -> List[Dict[str, Any]]:
    data = _get("/recommend/genre", {"tmdb_id": tmdb_id, "limit": limit})
    return data or []


@st.cache_data(ttl=300, show_spinner=False)
def api_recommend_tfidf(title: str, top_n: int = 12) -> List[Dict[str, Any]]:
    data = _get("/recommend/tfidf", {"title": title, "top_n": top_n})
    return data or []


@st.cache_data(ttl=180, show_spinner=False)
def api_movie_search_bundle(query: str, tfidf_top_n: int = 12, genre_limit: int = 12) -> Optional[Dict[str, Any]]:
    return _get("/movie/search", {"query": query, "tfidf_top_n": tfidf_top_n, "genre_limit": genre_limit})


# =========================================================
# SESSION STATE
# =========================================================
def init_state() -> None:
    defaults = {
        "view": "home",              # home | details | about
        "selected_movie_id": None,
        "selected_category": "popular",
        "search_query": "",
        "search_results": None,
        "_last_api_error": None,
        "movies_viewed": 0,
    }
    for k, v in defaults.items():
        st.session_state.setdefault(k, v)


def go_to_details(tmdb_id: int) -> None:
    st.session_state["view"] = "details"
    st.session_state["selected_movie_id"] = tmdb_id
    st.session_state["movies_viewed"] += 1


def go_home() -> None:
    st.session_state["view"] = "home"
    st.session_state["search_results"] = None


# =========================================================
# SMALL UI COMPONENTS
# =========================================================
def year_from_date(date_str: Optional[str]) -> str:
    if not date_str or len(date_str) < 4:
        return "N/A"
    return date_str[:4]


def render_stars(vote_average: Optional[float]) -> str:
    if vote_average is None:
        return "N/A"
    return f"⭐ {vote_average:.1f}"


def movie_card(movie: Dict[str, Any], key_prefix: str) -> None:
    """Render a single Netflix-style movie card with a 'View Details' button."""
    tmdb_id = movie.get("tmdb_id")
    title = movie.get("title") or "Untitled"
    poster = movie.get("poster_url") or PLACEHOLDER_POSTER
    year = year_from_date(movie.get("release_date"))
    rating = render_stars(movie.get("vote_average"))

    st.markdown(
        f"""
        <div class="movie-card">
            <div class="movie-poster-wrap">
                <img class="movie-poster" src="{poster}" onerror="this.src='{PLACEHOLDER_POSTER}'"/>
                <div class="rating-chip">{rating}</div>
            </div>
            <div class="movie-card-body">
                <div class="movie-card-title" title="{title}">{title}</div>
                <div class="movie-card-sub">{year}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if tmdb_id is not None:
        st.button("View Details", key=f"{key_prefix}_{tmdb_id}", on_click=go_to_details, args=(tmdb_id,))


def movie_grid(movies: List[Dict[str, Any]], key_prefix: str, cols_count: int = 6) -> None:
    if not movies:
        st.markdown(
            '<div class="empty-state">🎞️ No movies found. Try a different search or category.</div>',
            unsafe_allow_html=True,
        )
        return
    cols = st.columns(cols_count)
    for i, m in enumerate(movies):
        with cols[i % cols_count]:
            movie_card(m, key_prefix)


def hero_section(featured: Optional[Dict[str, Any]]) -> None:
    if not featured:
        return
    backdrop = featured.get("poster_url") or PLACEHOLDER_POSTER
    title = featured.get("title", "Featured")
    year = year_from_date(featured.get("release_date"))
    rating = render_stars(featured.get("vote_average"))

    st.markdown(
        f"""
        <div class="hero-container" style="background-image: url('{backdrop}');">
            <div class="hero-overlay"></div>
            <div class="hero-content">
                <span class="hero-badge">Featured</span>
                <div class="hero-title">{title}</div>
                <div class="hero-meta">{year} &nbsp;•&nbsp; {rating}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    c1, _ = st.columns([1, 5])
    with c1:
        st.markdown('<div class="primary-cta">', unsafe_allow_html=True)
        if st.button("▶ Explore Now", key="hero_explore"):
            go_to_details(featured["tmdb_id"])
        st.markdown("</div>", unsafe_allow_html=True)


def category_bar() -> None:
    st.markdown('<div class="section-title">Browse</div>', unsafe_allow_html=True)
    cols = st.columns(len(CATEGORIES))
    for i, (key, label) in enumerate(CATEGORIES):
        with cols[i]:
            active = st.session_state["selected_category"] == key
            wrap = '<div class="category-active">' if active else "<div>"
            st.markdown(wrap, unsafe_allow_html=True)
            if st.button(label, key=f"cat_{key}"):
                st.session_state["selected_category"] = key
                st.session_state["search_results"] = None
            st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        "".join(f'<span class="pill-disabled" title="Genre browsing not available in the current API">{g}</span>' for g in DISABLED_GENRE_PILLS),
        unsafe_allow_html=True,
    )
    st.caption("Genre pills above are disabled — the backend only supports genre recommendations from a *selected* movie, not a genre browse feed.")


def genre_chips(genres: List[dict]) -> None:
    if not genres:
        st.caption("No genre information available.")
        return
    st.markdown(
        "".join(f'<span class="chip chip-accent">{g.get("name","")}</span>' for g in genres),
        unsafe_allow_html=True,
    )


# =========================================================
# PAGES
# =========================================================
def render_navbar() -> None:
    c1, c2, c3 = st.columns([2, 5, 2])
    with c1:
        st.markdown("### 🎬 CineVerse")
    with c2:
        query = st.text_input(
            "Search",
            value=st.session_state["search_query"],
            placeholder="Search movies by title...",
            label_visibility="collapsed",
            key="search_input",
        )
    with c3:
        s1, s2 = st.columns(2)
        with s1:
            search_clicked = st.button("🔍 Search")
        with s2:
            if st.button("✖ Clear"):
                st.session_state["search_query"] = ""
                st.session_state["search_results"] = None
                st.rerun()

    if search_clicked and query.strip():
        st.session_state["search_query"] = query.strip()
        with st.spinner("Searching movies..."):
            results = api_tmdb_search(query.strip())
        st.session_state["search_results"] = results.get("results", [])
        st.session_state["view"] = "home"


def page_home() -> None:
    # Search results take priority over category feed
    if st.session_state.get("search_results") is not None:
        st.markdown(f'<div class="section-title">Results for “{st.session_state["search_query"]}”</div>', unsafe_allow_html=True)
        raw_results = st.session_state["search_results"]
        cards = [
            {
                "tmdb_id": m.get("id"),
                "title": m.get("title") or m.get("name"),
                "poster_url": f"https://image.tmdb.org/t/p/w500{m['poster_path']}" if m.get("poster_path") else None,
                "release_date": m.get("release_date"),
                "vote_average": m.get("vote_average"),
            }
            for m in raw_results
        ]
        movie_grid(cards, key_prefix="search")
        return

    category_bar()

    with st.spinner("Loading movies..."):
        movies = api_home(st.session_state["selected_category"], limit=24)

    if movies:
        hero_section(movies[0])

    label = dict(CATEGORIES).get(st.session_state["selected_category"], "Movies")
    st.markdown(f'<div class="section-title">{label}</div>', unsafe_allow_html=True)
    movie_grid(movies[1:] if movies else movies, key_prefix="home")


def page_details() -> None:
    tmdb_id = st.session_state.get("selected_movie_id")
    if tmdb_id is None:
        st.warning("No movie selected.")
        if st.button("← Back to Home"):
            go_home()
        return

    if st.button("← Back"):
        go_home()
        st.rerun()

    with st.spinner("Loading details..."):
        details = api_movie_details(tmdb_id)

    if not details:
        st.error("Could not load movie details from the API.")
        return

    col1, col2 = st.columns([1, 2])
    with col1:
        st.markdown('<div class="detail-poster">', unsafe_allow_html=True)
        st.image(details.get("poster_url") or PLACEHOLDER_POSTER, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown(f"## {details.get('title','')}")
        st.markdown(f"**Release date:** {details.get('release_date') or 'N/A'}")
        genre_chips(details.get("genres", []))
        st.markdown("#### Overview")
        st.write(details.get("overview") or "No overview available.")

    st.markdown('<div class="primary-cta">', unsafe_allow_html=True)
    show_recs = st.button("🎯 Recommend Similar Movies", key="rec_btn")
    st.markdown("</div>", unsafe_allow_html=True)

    if show_recs:
        st.session_state[f"show_recs_{tmdb_id}"] = True

    if st.session_state.get(f"show_recs_{tmdb_id}"):
        tab1, tab2 = st.tabs(["📚 Similar by Content (TF-IDF)", "🎭 Similar by Genre"])

        with tab1:
            with st.spinner("Finding similar movies..."):
                bundle = api_movie_search_bundle(details["title"], tfidf_top_n=12)
                resolved = []
                if bundle and bundle.get("tfidf_recommendations"):
                    for item in bundle["tfidf_recommendations"]:
                        if item.get("tmdb"):
                            resolved.append(item["tmdb"])
                        else:
                            resolved.append({
                                "tmdb_id": None,
                                "title": item.get("title", "Untitled"),
                                "poster_url": None,
                                "release_date": None,
                                "vote_average": None,
                            })
                else:
                    # Fallback to direct tfidf endpoint
                    tfidf_recs = api_recommend_tfidf(details["title"], top_n=12)
                    for r in tfidf_recs:
                        resolved.append({
                            "tmdb_id": None,
                            "title": r.get("title", "Untitled"),
                            "poster_url": None,
                            "release_date": None,
                            "vote_average": None,
                        })

            if resolved:
                movie_grid(resolved, key_prefix="tfidf")
            else:
                st.info("This title isn't in the local recommendation dataset, so no content-based matches were found.")


        with tab2:
            with st.spinner("Finding genre matches..."):
                genre_recs = api_recommend_genre(tmdb_id, limit=18)
            movie_grid(genre_recs, key_prefix="genre")


def page_about() -> None:
    st.markdown('<div class="section-title">About CineVerse</div>', unsafe_allow_html=True)
    st.write(
        "CineVerse is a movie discovery and recommendation platform built as a portfolio project, "
        "pairing a FastAPI backend with a TMDB-powered dataset and a TF-IDF content-based recommender."
    )
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### ✨ Features")
        st.markdown(
            "- Live TMDB-powered browse feeds (popular, trending, top rated, upcoming, now playing)\n"
            "- Instant title search\n"
            "- Rich movie detail pages\n"
            "- Content-based recommendations (TF-IDF cosine similarity)\n"
            "- Genre-based recommendations\n"
        )
    with c2:
        st.markdown("#### 🛠️ Tech Stack")
        st.markdown(
            "- **Backend:** FastAPI, pandas, scikit-learn TF-IDF\n"
            "- **Frontend:** Streamlit + custom CSS\n"
            "- **Data:** TMDB API\n"
        )
    st.markdown("#### 🔗 Links")
    st.markdown("- GitHub: `your-github-link-here`\n- Contact: `your-email-here`")


# =========================================================
# SIDEBAR
# =========================================================
def render_sidebar() -> None:
    with st.sidebar:
        st.markdown("## 🎬 CineVerse")
        st.caption("Netflix-style recommender")
        st.divider()

        if st.button("🏠 Home", use_container_width=True):
            go_home()
            st.rerun()
        if st.button("ℹ️ About", use_container_width=True):
            st.session_state["view"] = "about"
            st.rerun()

        st.divider()
        st.markdown("#### API Status")
        if st.button("↺ Retry", key="retry_health", use_container_width=True):
            api_health.clear()
            st.rerun()
        healthy = api_health()
        if healthy:
            st.success("Backend online")
        else:
            st.error("Backend unreachable")
            if st.session_state.get("_last_api_error"):
                st.caption(st.session_state["_last_api_error"])

        st.divider()
        st.markdown("#### Session Stats")
        st.metric("Movies viewed", st.session_state.get("movies_viewed", 0))
        st.caption(f"API: `{API_BASE_URL}`")


# =========================================================
# MAIN
# =========================================================
def main() -> None:
    init_state()
    inject_css()
    render_sidebar()
    render_navbar()

    view = st.session_state["view"]
    if view == "details":
        page_details()
    elif view == "about":
        page_about()
    else:
        page_home()


if __name__ == "__main__":
    main()