from flask import Flask, jsonify, request
from flask_cors import CORS
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, round as spark_round
import threading

app = Flask(__name__)
CORS(app)

# Connect to local Spark backend
spark = SparkSession.builder \
    .appName("MovieAnalyticsBackend") \
    .master("local[*]") \
    .getOrCreate()

# Demo movie data (same as frontend)
demo_movies = [
    {"id": 1, "title": "Toy Story (1995)", "genres": "Animation|Comedy", "category": "Hollywood", "avg_rating": 4.5, "rating_count": 300, "std_dev": 0.8, "user_rating": None},
    {"id": 296, "title": "Pulp Fiction (1994)", "genres": "Crime|Drama", "category": "Hollywood", "avg_rating": 4.8, "rating_count": 500, "std_dev": 0.9, "user_rating": None},
    {"id": 318, "title": "Shawshank Redemption (1994)", "genres": "Crime|Drama", "category": "Hollywood", "avg_rating": 4.9, "rating_count": 600, "std_dev": 0.4, "user_rating": None},
    {"id": 5001, "title": "3 Idiots (2009)", "genres": "Comedy|Drama", "category": "Bollywood", "avg_rating": 4.7, "rating_count": 350, "std_dev": 0.5, "user_rating": None},
    {"id": 1002, "title": "Parasite (2019)", "genres": "Comedy|Thriller", "category": "World Cinema", "avg_rating": 4.9, "rating_count": 550, "std_dev": 0.4, "user_rating": None},
    {"id": 6001, "title": "Spirited Away (2001)", "genres": "Animation|Adventure|Fantasy", "category": "Anime", "avg_rating": 4.8, "rating_count": 420, "std_dev": 0.4, "user_rating": None}
]

movies_df = spark.createDataFrame(demo_movies)
movies_df.cache()
movies_lock = threading.Lock()

@app.route('/api/movies', methods=['GET'])
def get_movies():
    print("[Spark Backend] Fetching movie analytics data from Spark...")
    with movies_lock:
        movies_df.persist()
        movies_df.count()
        movies_df.show(1)
        data = movies_df.toPandas().to_dict(orient='records')
    return jsonify(data)

@app.route('/api/rate', methods=['POST'])
def rate_movie():
    data = request.json
    movie_id = data.get('movieId')
    rating = data.get('rating')
    print(f"[Spark Backend] Received Rating: MovieID={movie_id}, Rating={rating}")
    global movies_df
    with movies_lock:
        movie_row = movies_df.filter(col('id') == movie_id).collect()
        if not movie_row:
            return jsonify({"status": "error", "message": "Movie not found"}), 404
        m = movie_row[0]
        old_total = m['avg_rating'] * m['rating_count']
        new_count = m['rating_count'] + 1
        new_avg = round((old_total + rating) / new_count, 2)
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
        movies_df.persist()
        movies_df.count()
        movies_df.show(1)
    return jsonify({"status": "success", "message": "Rating submitted to Spark pipeline"})

if __name__ == '__main__':
    print("-------------------------------------------------------")
    print(" Spark Backend Running on Port 8080 (PySpark)")
    print(" Connect your HTML frontend to: http://localhost:8080")
    print("-------------------------------------------------------")
    app.run(port=8080, debug=True)
