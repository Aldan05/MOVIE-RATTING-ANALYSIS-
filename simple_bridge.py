from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/api/spark-ui')
def get_spark_ui():
    """Return the Spark UI URL"""
    return jsonify({
        "spark_ui_url": "http://localhost:4044",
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
    print("Simple Bridge Server Running on Port 8080")
    print("Spark UI at: http://localhost:4044")
    app.run(host='0.0.0.0', port=8080, debug=False)