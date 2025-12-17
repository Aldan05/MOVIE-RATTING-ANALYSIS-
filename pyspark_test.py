import os
import sys
from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, StringType, IntegerType

# Print environment variables to verify setup
print("SPARK_HOME:", os.environ.get('SPARK_HOME'))
print("JAVA_HOME:", os.environ.get('JAVA_HOME'))
print("HADOOP_HOME:", os.environ.get('HADOOP_HOME'))

# Create Spark session
spark = SparkSession.builder \
    .appName("PySpark Setup Test") \
    .config("spark.sql.adaptive.enabled", "true") \
    .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
    .getOrCreate()

print("Spark Session created successfully!")
print("Spark Version:", spark.version)

# Test with a simple DataFrame
data = [("Alice", 25), ("Bob", 30), ("Charlie", 35)]
columns = ["Name", "Age"]

df = spark.createDataFrame(data, columns)
df.show()

# Test loading CSV files from your project
movies_path = "Backend/movies.csv"
ratings_path = "Backend/ratings.csv"

if os.path.exists(movies_path):
    print(f"\nLoading movies data from {movies_path}")
    movies_df = spark.read.option("header", "true").csv(movies_path)
    movies_df.show(5)
else:
    print(f"\nMovies file not found at {movies_path}")

if os.path.exists(ratings_path):
    print(f"\nLoading ratings data from {ratings_path}")
    ratings_df = spark.read.option("header", "true").csv(ratings_path)
    ratings_df.show(5)
else:
    print(f"\nRatings file not found at {ratings_path}")

# Stop the Spark session
spark.stop()
print("\nSpark session stopped.")