import os
import sys
from flask import Flask, jsonify, request
from flask_cors import CORS
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, avg, count, stddev, round as spark_round
from pyspark.sql.types import StructType, StructField, IntegerType, StringType, DoubleType
import threading

# Initialize Flask App
app = Flask(__name__)
CORS(app)

# --- SPARK SESSION ---
spark = SparkSession.builder \
    .appName("MovieAnalyticsBackend") \
    .master("local[*]") \
    .config("spark.ui.enabled", "false") \
    .getOrCreate()

# --- IN-MEMORY MOVIE DATA (matches index.html DEMO_DATA) ---
demo_movies = [
    (1, "Toy Story (1995)", "Animation|Comedy", "Hollywood", 4.5, 300, 0.8, None),
    (296, "Pulp Fiction (1994)", "Crime|Drama", "Hollywood", 4.8, 500, 0.9, None),
    (318, "Shawshank Redemption (1994)", "Crime|Drama", "Hollywood", 4.9, 600, 0.4, None),
    (356, "Forrest Gump (1994)", "Drama|Romance", "Hollywood", 4.6, 450, 0.7, None),
    (858, "The Godfather (1972)", "Crime|Drama", "Hollywood", 4.9, 550, 0.5, None),
    (1001, "The Matrix (1999)", "Action|Sci-Fi", "Hollywood", 4.7, 520, 0.6, None),
    (1002, "Parasite (2019)", "Comedy|Thriller", "World Cinema", 4.9, 550, 0.4, None),
    (1003, "Amélie (2001)", "Comedy|Romance", "World Cinema", 4.6, 380, 0.5, None),
    (1004, "Oldboy (2003)", "Action|Drama|Mystery", "World Cinema", 4.5, 320, 0.7, None),
    (1005, "City of God (2002)", "Crime|Drama", "World Cinema", 4.7, 390, 0.6, None),
    (2001, "Lagaan (2001)", "Drama|Musical|Sport", "Bollywood", 4.6, 310, 0.5, None),
    (2002, "Dangal (2016)", "Action|Biography|Drama", "Bollywood", 4.8, 480, 0.4, None),
    (2003, "3 Idiots (2009)", "Comedy|Drama", "Bollywood", 4.7, 350, 0.5, None),
    (2004, "PK (2014)", "Comedy|Drama|Fantasy", "Bollywood", 4.5, 330, 0.6, None),
    (2005, "Bajrangi Bhaijaan (2015)", "Action|Drama", "Bollywood", 4.6, 360, 0.5, None),
    (3001, "Seven Samurai (1954)", "Action|Drama", "World Cinema", 4.8, 290, 0.4, None),
    (3002, "Seven (1995)", "Crime|Drama|Mystery", "Hollywood", 4.6, 480, 0.6, None),
    (3003, "Se7en (1995)", "Crime|Drama|Thriller", "Hollywood", 4.7, 510, 0.5, None),
    (4001, "Inception (2010)", "Action|Adventure|Sci-Fi", "Hollywood", 4.8, 620, 0.5, None),
    (4002, "The Dark Knight (2008)", "Action|Crime|Drama", "Hollywood", 4.9, 700, 0.4, None),
    (5001, "3 Idiots (2009)", "Comedy|Drama", "Bollywood", 4.7, 350, 0.5, None),
    (5002, "Dilwale Dulhania Le Jayenge (1995)", "Comedy|Drama|Romance", "Bollywood", 4.6, 320, 0.6, None),
    (5003, "Sholay (1975)", "Action|Adventure|Comedy", "Bollywood", 4.8, 280, 0.4, None),
    (5004, "Lagaan (2001)", "Drama|Musical|Sport", "Bollywood", 4.6, 310, 0.5, None),
    (5005, "Baahubali: The Beginning (2015)", "Action|Drama|Fantasy", "Bollywood", 4.5, 410, 0.6, None),
    (7001, "Pan's Labyrinth (2006)", "Drama|Fantasy|War", "World Cinema", 4.8, 430, 0.4, None),
    (7002, "Amélie (2001)", "Comedy|Romance", "World Cinema", 4.6, 380, 0.5, None),
    (7003, "Life Is Beautiful (1997)", "Comedy|Drama|War", "World Cinema", 4.7, 420, 0.6, None),
    (6001, "Spirited Away (2001)", "Animation|Adventure|Fantasy", "Anime", 4.8, 420, 0.4, None),
    (6002, "Your Name (2016)", "Animation|Drama|Fantasy", "Anime", 4.7, 390, 0.5, None),
    (6022, "Attack on Titan (2013)", "Animation|Action|Fantasy", "Anime", 4.8, 500, 0.4, None)
]

# Define schema for the movies DataFrame
schema = StructType([
    StructField("id", IntegerType(), True),
    StructField("title", StringType(), True),
    StructField("genres", StringType(), True),
    StructField("category", StringType(), True),
    StructField("avg_rating", DoubleType(), True),
    StructField("rating_count", IntegerType(), True),
    StructField("std_dev", DoubleType(), True),
    StructField("user_rating", DoubleType(), True)
])

# Create Spark DataFrame from demo_movies with explicit schema
movies_df = spark.createDataFrame(demo_movies, schema)
movies_df.cache()
movies_lock = threading.Lock()


# --- API ENDPOINTS ---

@app.route('/api/movies', methods=['GET'])
def get_movies():
    """
    Returns the full list of movies from Spark DataFrame to the frontend.
    Triggers Spark actions for UI Stages and Storage.
    """
    print(" [Spark Bridge] Fetching movie analytics data from Spark...")
    with movies_lock:
        # Unpersist first to avoid Spark cache confusion
        movies_df.unpersist(blocking=True)
        movies_df.persist()
        # Force Spark to materialize the cache and show in Storage/Stages
        movies_df.count()
        movies_df.show(1)
        data = movies_df.toPandas().to_dict(orient='records')
    return jsonify(data)


@app.route('/api/status')
def get_status():
    """Return the status of the backend services"""
    return jsonify({
        "status": "running",
        "services": {
            "spark_backend": "active",
            "web_server": "active"
        }
    })


@app.route('/api/spark-ui')
def get_spark_ui():
    """Return the Spark UI URL"""
    return jsonify({
        "spark_ui_url": "http://localhost:4040",
        "status": "active"
    })


@app.route('/api/rate', methods=['POST'])
def rate_movie():
    """
    Receives rating from frontend and updates the Spark DataFrame in memory.
    Triggers Spark actions for UI Stages and Storage.
    """
    data = request.json
    movie_id = data.get('movieId')
    rating = data.get('rating')
    print(f" [Spark Bridge] Received Rating: MovieID={movie_id}, Rating={rating}")
    global movies_df
    with movies_lock:
        # Get the movie row
        movie_row = movies_df.filter(col('id') == movie_id).collect()
        if not movie_row:
            return jsonify({"status": "error", "message": "Movie not found"}), 404
        m = movie_row[0]
        # Update rating_count and avg_rating
        old_total = m['avg_rating'] * m['rating_count']
        new_count = m['rating_count'] + 1
        new_avg = round((old_total + rating) / new_count, 2)
        # Update user_rating for this session (not persistent)
        # Update the DataFrame
        updated_df = movies_df.withColumn(
            'avg_rating',
            spark_round(
                col('avg_rating') + ((rating - col('avg_rating')) / (col('rating_count') + 1)), 2
            ).when(col('id') == movie_id, spark_round((old_total + rating) / new_count, 2)).otherwise(col('avg_rating'))
        ).withColumn(
            'rating_count',
            (col('rating_count') + 1).when(col('id') == movie_id, col('rating_count') + 1).otherwise(col('rating_count'))
        ).withColumn(
            'user_rating',
            col('user_rating').when(col('id') == movie_id, rating).otherwise(col('user_rating'))
        )
        movies_df = updated_df
        # Unpersist first to avoid Spark cache confusion
        movies_df.unpersist(blocking=True)
        movies_df.persist()
        # Force Spark to materialize the cache and show in Storage/Stages
        movies_df.count()
        movies_df.show(1)
    return jsonify({"status": "success", "message": "Rating submitted to Spark pipeline"})


if __name__ == '__main__':
    print("-------------------------------------------------------")
    print(" Spark Bridge Server Running on Port 8080 (with PySpark backend)")
    print(" Connect your HTML frontend to: http://localhost:8080")
    print("-------------------------------------------------------")
    app.run(port=8080, debug=True)