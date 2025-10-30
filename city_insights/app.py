from flask import Flask, render_template, request, jsonify, redirect, url_for
import pymysql
import requests

app = Flask(__name__)

# ==========================
# CONFIG
# ==========================
DB_HOST = "localhost"
DB_USER = "root"
DB_PASS = "Deepkeet30*"          # your MySQL password
DB_NAME = "city_insights"        # your DB name

GOOGLE_PLACES_API_KEY = "AIzaSyAGzi87OWjXGcJhz95jn9uD_khGZou5SrM"  # your key

# ==========================
# DB helper
# ==========================
def get_conn():
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor
    )


# ==========================
# ROUTES
# ==========================

@app.route("/")
def home():
    # show simple landing page -> templates/home.html
    return render_template("home.html")


@app.route("/cities")
def cities():
    """Show list of cities from table `city`."""
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("SELECT city_id, name, population, state_id FROM city ORDER BY name;")
        rows = cur.fetchall()
    conn.close()
    return render_template("cities.html", cities=rows)


@app.route("/categories")
def categories():
    """Show list of categories from table `category`."""
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("SELECT category_id, name FROM category ORDER BY name;")
        rows = cur.fetchall()
    conn.close()
    return render_template("categories.html", categories=rows)


@app.route("/realtime")
def realtime():
    """
    Page with dropdowns (city, category) to call Google Places.
    """
    conn = get_conn()
    with conn.cursor() as cur:
        # load cities
        cur.execute("SELECT city_id, name FROM city ORDER BY name;")
        cities = cur.fetchall()

        # load categories
        cur.execute("SELECT category_id, name FROM category ORDER BY name;")
        categories = cur.fetchall()
    conn.close()

    return render_template(
        "google_places.html",
        cities=cities,
        categories=categories
    )


# -------------------------------------------------
# (extra) ADD PLACE – this stops the BuildError
# -------------------------------------------------
@app.route("/add_place", methods=["GET", "POST"])
def add_place():
    """
    Simple route so that url_for('add_place') in your template
    does not crash. Later you can make it insert into DB.
    """
    if request.method == "GET":
        # you can make templates/add_place.html
        return render_template("add_place.html")

    # POST
    name = request.form.get("name")
    city_id = request.form.get("city_id")
    category_id = request.form.get("category_id")

    # if you have a table e.g. `place`, insert here
    # for now just return JSON
    return jsonify({
        "status": "ok",
        "name": name,
        "city_id": city_id,
        "category_id": category_id
    })


# -------------------------------------------------
# AJAX endpoint that calls Google Places API
# -------------------------------------------------
@app.route("/api/google-places", methods=["POST"])
def api_google_places():
    """
    Expects JSON like:
    {
      "city": "Detroit",
      "category": "Cafe"
    }
    Calls Google Places API and returns JSON to frontend.
    """
    data = request.json or {}
    city_name = data.get("city")
    category = data.get("category")

    if not city_name or not category:
        return jsonify({"error": "City and category are required"}), 400

    # Google Places API (new)
    url = "https://places.googleapis.com/v1/places:searchText"

    payload = {
        "textQuery": f"{category} in {city_name}, Michigan",
        "maxResultCount": 10
    }

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": GOOGLE_PLACES_API_KEY,
        # ask only for the fields we care about
        "X-Goog-FieldMask": "places.displayName,places.formattedAddress,places.rating,places.priceLevel"
    }

    r = requests.post(url, json=payload, headers=headers)

    # send back whatever Google returned
    try:
        return jsonify(r.json())
    except Exception:
        return jsonify({"error": "Google returned non-JSON", "raw": r.text}), 500


# -------------------------------------------------
# USER REVIEWS (NEW)
# -------------------------------------------------
@app.route("/submit_review", methods=["POST"])
def submit_review():
    """
    Saves a user-written review into DB.
    Expects JSON: { city, place, review, rating }
    """
    data = request.json or {}
    city = data.get("city")
    place = data.get("place")
    review = data.get("review")
    rating = data.get("rating")

    if not city or not place or not review:
        return jsonify({"error": "city, place and review are required"}), 400

    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO reviews (city, place, review, rating)
            VALUES (%s, %s, %s, %s)
        """, (city, place, review, rating))
        conn.commit()
    conn.close()

    return jsonify({"message": "Review submitted!"})


@app.route("/reviews")
def reviews():
    """
    Show all user reviews
    """
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("""
            SELECT review_id, city, place, review, rating, created_at
            FROM reviews
            ORDER BY created_at DESC;
        """)
        rows = cur.fetchall()
    conn.close()
    # you have reviews_list.html in your templates
    return render_template("reviews_list.html", reviews=rows)


# ==========================
# MAIN
# ==========================
if __name__ == "__main__":
    app.run(debug=True)
