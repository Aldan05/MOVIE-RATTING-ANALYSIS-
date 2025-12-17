import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, avg, count, desc

# Create Spark session
spark = SparkSession.builder \
    .appName("Movie Analytics Example") \
    .config("spark.sql.adaptive.enabled", "true") \
    .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
    .getOrCreate()

print("Spark Session created successfully!")

# Load the datasets
movies_df = spark.read.option("header", "true").csv("Backend/movies.csv")
ratings_df = spark.read.option("header", "true").csv("Backend/ratings.csv")

# Convert data types
ratings_df = ratings_df.withColumn("rating", col("rating").cast("double"))
ratings_df = ratings_df.withColumn("userId", col("userId").cast("int"))
ratings_df = ratings_df.withColumn("movieId", col("movieId").cast("int"))

# Show basic info
print(f"Number of movies: {movies_df.count()}")
print(f"Number of ratings: {ratings_df.count()}")

# Join movies and ratings
movie_ratings_df = ratings_df.join(movies_df, "movieId")

# Calculate average rating per movie
avg_ratings_df = movie_ratings_df.groupBy("movieId", "title") \
    .agg(avg("rating").alias("avg_rating"), count("rating").alias("num_ratings")) \
    .filter(col("num_ratings") >= 10) \
    .orderBy(desc("avg_rating"))

print("Top 10 highest rated movies (with at least 10 ratings):")
avg_ratings_df.show(10, truncate=False)

# Find most rated movies
most_rated_df = movie_ratings_df.groupBy("movieId", "title") \
    .agg(count("rating").alias("num_ratings")) \
    .orderBy(desc("num_ratings"))

print("Top 10 most rated movies:")
most_rated_df.show(10, truncate=False)

# Calculate average rating for each genre
# This requires splitting the genres column and exploding it
from pyspark.sql.functions import explode, split

genres_df = movies_df.select("movieId", "title", explode(split(col("genres"), "\\|")).alias("genre"))
genre_ratings_df = ratings_df.join(genres_df, "movieId")
genre_avg_df = genre_ratings_df.groupBy("genre") \
    .agg(avg("rating").alias("avg_rating"), count("rating").alias("num_ratings")) \
    .filter(col("num_ratings") >= 100) \
    .orderBy(desc("avg_rating"))

print("Average ratings by genre (genres with at least 100 ratings):")
genre_avg_df.show(20, truncate=False)

# Stop the Spark session
spark.stop()
print("\nSpark session stopped.")