from pyspark.sql import SparkSession
import time

# Create Spark session with UI enabled
spark = SparkSession.builder \
    .appName("MovieAnalyticsSparkUI") \
    .config("spark.ui.enabled", "true") \
    .config("spark.ui.port", "4040") \
    .config("spark.sql.adaptive.enabled", "true") \
    .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
    .getOrCreate()

# Print the Spark UI URL
ui_url = spark.sparkContext.uiWebUrl
print(f"Spark UI is running at: {ui_url}")
print("Keep this process running to maintain the Spark UI")

# Create a simple DataFrame to show some activity in the UI
data = [("Alice", 25), ("Bob", 30), ("Charlie", 35)]
columns = ["Name", "Age"]
df = spark.createDataFrame(data, columns)
df.createOrReplaceTempView("people")

# Run a simple query to show in the UI
result = spark.sql("SELECT * FROM people WHERE Age > 25")
result.show()

# Keep the application running
try:
    while True:
        # Run a simple count query periodically to show activity
        count = df.count()
        print(f"DataFrame count: {count}")
        time.sleep(30)  # Sleep for 30 seconds
except KeyboardInterrupt:
    print("Stopping Spark application...")
    spark.stop()