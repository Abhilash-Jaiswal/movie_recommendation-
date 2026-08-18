# 🎬 Movie Recommendation System

A full-stack web application that recommends movies based on content similarity and genre preferences using machine learning. The system combines TF-IDF vectorization, genre-based filtering, and TMDB API integration to provide personalized movie recommendations.

---

## 🌟 Features

- **Content-Based Recommendations**: Uses TF-IDF vectorization to find movies similar to user selections based on plot descriptions
- **Genre-Based Filtering**: Recommends movies from the same genres with high ratings
- **Movie Details**: Displays comprehensive movie information including posters, release dates, ratings, and synopses
- **Modern UI**: Clean and responsive Streamlit interface with beautiful card layouts
- **TMDB Integration**: Fetches real movie data, posters, and metadata from The Movie Database (TMDB) API
- **Search Functionality**: Search for movies and get instant recommendations
- **Deployed**: Live application hosted on Render

---

## 📸 Project Screenshots

### Homepage / Search View

![Homepage Screenshot](./images/Screenshot_18-8-2026_113245_localhost.jpeg)

Main search interface showing the movie search input and UI layout.

### Movie Details & Recommendations

![Recommendations View](./images/Screenshot_18-8-2026_113259_localhost.jpeg)

Movie details page with content-based and genre-based recommendations.

### Recommendations Display

![Additional Recommendations](./images/Screenshot_18-8-2026_11340_localhost.jpeg)

Enhanced view of movie recommendation results.

### Movie Selection & Details

![Movie Details View](./images/Screenshot_18-8-2026_113413_localhost.jpeg)

Detailed movie information and recommendation interface.

---

## 🏗️ Project Architecture

```
┌─────────────────────────────────────────────────────────┐
│           Streamlit Frontend (app.py)                   │
│       - User Interface & Interaction                    │
│       - Movie Search & Browsing                         │
└────────────────┬────────────────────────────────────────┘
                 │ HTTP Requests
                 │
┌────────────────▼────────────────────────────────────────┐
│         FastAPI Backend (main.py)                       │
│  - API Endpoints & Business Logic                       │
│  - TF-IDF Similarity Calculation                        │
│  - Genre-Based Recommendations                          │
└────────────────┬────────────────────────────────────────┘
                 │
    ┌────────────┼────────────┬──────────────┐
    │            │            │              │
    ▼            ▼            ▼              ▼
┌─────────┐ ┌────────┐ ┌──────────┐ ┌───────────┐
│ ML      │ │Movie   │ │ TMDB     │ │ Movie     │
│Models   │ │Data    │ │ API      │ │ Metadata  │
│(TF-IDF) │ │(df)    │ │Integration   │ (CSV)     │
└─────────┘ └────────┘ └──────────┘ └───────────┘
```

---

## 🛠️ Tech Stack

### Frontend

- **Streamlit** - Web UI framework for data applications
- **Python** - Core language
- **Requests** - HTTP client for API calls

### Backend

- **FastAPI** - Modern, fast web framework
- **Uvicorn** - ASGI application server
- **Scikit-learn** - Machine learning library (TF-IDF)
- **Pandas & NumPy** - Data manipulation
- **SciPy** - Scientific computing

### External Services

- **TMDB API** - Movie data and images
- **Render** - Cloud deployment platform

### Data

- **movies_metadata.csv** - Movie dataset
- **Pickle Models** - Serialized TF-IDF and indices for fast loading

---

## 📋 Installation & Setup

### Prerequisites

- Python 3.8+
- pip (Python package manager)
- TMDB API Key (get it free at https://www.themoviedb.org/settings/api)

### Local Development

1. **Clone the repository**

   ```bash
   git clone https://github.com/yourusername/movie-recommendation.git
   cd Movie_Recommendation
   ```

2. **Create virtual environment**

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the root directory:

   ```
   TMDB_API_KEY=your_tmdb_api_key_here
   ```

5. **Run the application**

   **Option A: Using Streamlit (Frontend only)**

   ```bash
   streamlit run app.py
   ```

   Or use the batch file on Windows:

   ```bash
   run_streamlit.bat
   ```

   **Option B: Full Stack (Backend + Frontend)**

   Terminal 1 - Start FastAPI backend:

   ```bash
   uvicorn main:app --reload --host 127.0.0.1 --port 8000
   ```

   Terminal 2 - Start Streamlit frontend:

   ```bash
   streamlit run app.py
   ```

---

## 📁 Project Structure

```
Movie_Recommendation/
├── app.py                      # Streamlit frontend application
├── main.py                     # FastAPI backend server
├── movies.ipynb                # Jupyter notebook for data exploration & model training
├── movies_metadata.csv         # Movie dataset
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (not in git)
├── .gitignore                  # Git ignore file
├── readme.md                   # This file
│
├── # Serialized ML Models (generated during training)
├── df.pkl                      # Pickled movie dataframe
├── indices.pkl                 # Movie index mapping
├── tfidf.pkl                   # TF-IDF vectorizer object
├── tfidf_matrix.pkl            # Pre-computed TF-IDF matrix
│
├── # Configuration
├── .streamlit/                 # Streamlit config directory
├── .streamlit/config.toml      # Streamlit configuration
│
├── # Deployment
├── run_streamlit.bat           # Windows batch file to run Streamlit
├── .env                        # Environment configuration
│
└── # Virtual Environment & Cache
    ├── venv/                   # Virtual environment (not in git)
    └── __pycache__/            # Python cache (not in git)
```

---

## 🚀 API Endpoints

### Base URL

- **Local**: `http://127.0.0.1:8000`
- **Production**: `https://movie-rec-466x.onrender.com`

### Endpoints

#### 1. Search & Get Recommendations

```http
GET /search
Query Parameters:
  - query (string): Movie title to search for
  - limit (int, optional): Number of recommendations (default: 10)

Response:
{
  "query": "The Matrix",
  "movie_details": {
    "tmdb_id": 603,
    "title": "The Matrix",
    "overview": "...",
    "release_date": "1999-03-31",
    "poster_url": "...",
    "genres": [...]
  },
  "tfidf_recommendations": [
    {
      "title": "...",
      "score": 0.95,
      "tmdb": {...}
    }
  ],
  "genre_recommendations": [...]
}
```

#### 2. Get Movie Details

```http
GET /movie/{tmdb_id}
Response:
{
  "tmdb_id": 603,
  "title": "The Matrix",
  "overview": "...",
  "poster_url": "...",
  "genres": [...]
}
```

---

## 🤖 Machine Learning Models

### TF-IDF Similarity

- **Purpose**: Find movies with similar plot descriptions
- **Method**: Cosine similarity on TF-IDF vectorized movie overviews
- **Output**: Top N recommendations based on text similarity

### Genre-Based Filtering

- **Purpose**: Recommend popular movies from the same genres
- **Method**: Filter movies by genre and sort by rating/popularity
- **Output**: Genre-matched recommendations

---

## 📊 Data Processing

The project uses `movies.ipynb` for:

- Loading and exploring the movie dataset
- Preprocessing movie metadata
- Training the TF-IDF model
- Generating pickle files for model persistence
- Testing recommendation algorithms

---

## 🌐 Deployment

This application is deployed on **Render**:

- **API**: https://movie-rec-466x.onrender.com
- **Auto-deploys** on git push to main branch
- **Free tier** with ~30-second cold start

### Deploy Manually

```bash
git add .
git commit -m "Update movie recommendation system"
git push origin main
```

---

## 📦 Dependencies

See `requirements.txt` for complete list:

- `fastapi` - Web framework
- `streamlit` - UI framework
- `pandas` - Data analysis
- `scikit-learn` - Machine learning
- `python-dotenv` - Environment variables
- `uvicorn` - ASGI server
- And more...

Install all dependencies:

```bash
pip install -r requirements.txt
```

---

## 🔐 Environment Variables

Create a `.env` file in the root directory:

```env
# TMDB API Configuration
TMDB_API_KEY=your_api_key_here

# Optional: API Server Configuration
API_BASE_URL=http://127.0.0.1:8000
```

⚠️ **Never commit `.env` to git** - it's in `.gitignore`

---

## 🐛 Troubleshooting

### Issue: TMDB API Key Error

**Solution**: Ensure `.env` file exists with valid `TMDB_API_KEY`

### Issue: Connection Refused (Cannot connect to API)

**Solution**: Make sure FastAPI backend is running on port 8000

### Issue: Slow Recommendations

**Solution**: Pre-computed TF-IDF matrix is loaded from pickle files for performance

### Issue: Missing Movie Data

**Solution**: Ensure `df.pkl` is present; regenerate by running `movies.ipynb`

---

## 💡 Future Enhancements

- [ ] Collaborative filtering for user-based recommendations
- [ ] User accounts and watch history
- [ ] Rating system and personalized recommendations
- [ ] Advanced filtering (year, rating range, language)
- [ ] Movie trailers integration
- [ ] User preferences and recommendation feedback
- [ ] Caching layer for improved performance
- [ ] Advanced search with autocomplete

---

## 📝 Usage Examples

### Example 1: Find movies similar to "The Matrix"

1. Open Streamlit app
2. Search for "The Matrix"
3. View content-based recommendations
4. Browse genre-matched movies

### Example 2: Using the API

```python
import requests

response = requests.get(
    "http://127.0.0.1:8000/search",
    params={"query": "Inception", "limit": 5}
)
recommendations = response.json()
print(recommendations)
```

---

## 📄 License

This project is open source and available under the MIT License.

---

## 👤 Author

**Your Name**

- GitHub: [@yourusername](https://github.com/yourusername)
- Email: your.email@example.com

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📞 Support

If you encounter any issues or have questions:

- Open an [GitHub Issue](https://github.com/yourusername/movie-recommendation/issues)
- Check existing [Documentation](./readme.md)
- Review the [Jupyter Notebook](./movies.ipynb) for examples

---

## 🔗 Links

- **Live App**: https://movie-rec-466x.onrender.com
- **API Docs**: https://movie-rec-466x.onrender.com/docs (when deployed)
- **TMDB API**: https://www.themoviedb.org/settings/api
- **Streamlit Docs**: https://docs.streamlit.io
- **FastAPI Docs**: https://fastapi.tiangolo.com

---

**Last Updated**: 2026-08-18
