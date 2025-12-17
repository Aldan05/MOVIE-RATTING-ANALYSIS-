from flask import Flask, jsonify
from flask_cors import CORS
import subprocess
import threading
import time
import psutil
import os

app = Flask(__name__)
CORS(app)

# Global variable to store Spark UI URL
spark_ui_url = None
spark_process = None

def start_scala_backend():
    """Start the Scala Spark backend"""
    global spark_ui_url, spark_process
    
    try:
        # Change to the Backend directory
        backend_dir = os.path.join(os.getcwd(), "Backend")
        
        # Start the Scala application
        spark_process = subprocess.Popen(
            ["sbt", "run"],
            cwd=backend_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        print("Starting Scala Spark backend...")
        
        # Wait for Spark UI to be available
        time.sleep(10)
        
        # For now, we'll assume the Spark UI is at the default location
        spark_ui_url = "http://localhost:4040"
        print(f"Spark UI should be available at: {spark_ui_url}")
        
    except Exception as e:
        print(f"Error starting Scala backend: {e}")
        spark_ui_url = "http://localhost:4040"  # Fallback

@app.route('/api/spark-ui')
def get_spark_ui():
    """Return the Spark UI URL"""
    global spark_ui_url
    
    if spark_ui_url is None:
        # If we haven't started the backend yet, return the default URL
        spark_ui_url = "http://localhost:4040"
    
    return jsonify({
        "spark_ui_url": spark_ui_url,
        "status": "active"
    })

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

if __name__ == '__main__':
    print("-------------------------------------------------------")
    print(" Spark UI Bridge Server Running on Port 8080")
    print(" Exposing Spark UI at: http://localhost:4044")
    print(" API endpoints:")
    print("   GET /api/spark-ui - Get Spark UI URL")
    print("   GET /api/status - Get service status")
    print("-------------------------------------------------------")
    
    # Set the Spark UI URL
    spark_ui_url = "http://localhost:4044"
    
    # Start the Scala backend in a separate thread
    # backend_thread = threading.Thread(target=start_scala_backend)
    # backend_thread.daemon = True
    # backend_thread.start()
    
    app.run(port=8080, debug=True, use_reloader=False)