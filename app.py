import requests
from flask import Flask, render_template, request, url_for

app = Flask(__name__)
API_KEY = "06960dac9fc016cc75a55fc3ebf2b24d"  # your API key

def safe_get(url):
    response = requests.get(url)
    data = response.json()
    return data.get('results', [])

def get_recommended_movies():
    url = f"https://api.themoviedb.org/3/movie/popular?api_key={API_KEY}&language=en-US&page=1"
    movies = []
    for item in safe_get(url)[:10]:
        if item.get('poster_path'):
            movies.append({
                "id": item['id'],
                "title": item['title'],
                "poster": "https://image.tmdb.org/t/p/w500" + item['poster_path']
            })
    return movies

def get_latest_movies():
    url = f"https://api.themoviedb.org/3/discover/movie?api_key={API_KEY}&sort_by=release_date.desc"
    movies = []
    for item in safe_get(url)[:40]:
        if item.get('poster_path'):
            movies.append({
                "id": item['id'],
                "title": item['title'],
                "poster": "https://image.tmdb.org/t/p/w500" + item['poster_path'],
                "year": item.get('release_date', '')[:4],
                "backdrop": "https://image.tmdb.org/t/p/w780" + item['backdrop_path'] if item.get('backdrop_path') else "https://via.placeholder.com/1280x720",
                "overview": item.get('overview', 'No description available')
            })
    return movies

@app.route("/", methods=["GET", "POST"])
def home():
    recommended = get_recommended_movies()
    latest_movies = get_latest_movies()
    if request.method == "POST":
        query = request.form.get("search")
        if not query or not query.strip():
            return render_template("home.html", recommended=recommended, latest_movies=latest_movies)

        url = f"https://api.themoviedb.org/3/search/movie?api_key={API_KEY}&query={query.strip()}"
        results = []
        for item in safe_get(url):
            if item.get('poster_path'):
                results.append({
                    "id": item['id'],
                    "title": item['title'],
                    "poster": "https://image.tmdb.org/t/p/w500" + item['poster_path']
                })
        return render_template("search.html", results=results, query=query.strip())
    return render_template("home.html", recommended=recommended, latest_movies=latest_movies)

@app.route("/movie/<int:movie_id>")
def movie_detail(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}&language=en-US&append_to_response=credits"
    response = requests.get(url)
    data = response.json()
    movie = {
        "title": data.get('title', 'Unknown'),
        "poster": "https://image.tmdb.org/t/p/w500" + data['poster_path'] if data.get('poster_path') else url_for('static', filename='no_poster.png'),
        "backdrop": "https://image.tmdb.org/t/p/w780" + data['backdrop_path'] if data.get('backdrop_path') else "https://via.placeholder.com/1280x720",
        "overview": data.get('overview', 'No description available'),
        "cast": [actor['name'] for actor in data.get('credits', {}).get('cast', [])[:10]]
    }
    return render_template("detail.html", movie=movie)

if __name__ == "__main__":
    app.run(debug=True)




