
import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from pymongo import MongoClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Application configuration
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY")

if not app.config["JWT_SECRET_KEY"]:
    raise RuntimeError("JWT_SECRET_KEY is missing from .env")

app.config["JWT_ACCESS_TOKEN_EXPIRES"] = 3600

# Enable React frontend communication
CORS(app, resources={
    r"/api/*": {"origins": ["http://localhost:5173"]}
})

# Initialize JWT
jwt = JWTManager(app)

# Connect to MongoDB
mongo_uri = os.getenv("MONGO_URI")

if not mongo_uri:
    raise RuntimeError("MONGO_URI is missing from .env")

client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
db = client.get_default_database()

# Test route
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Time-Based Access Window System API is running"
    })

# Database connection test
@app.route("/api/health", methods=["GET"])
def health():
    try:
        client.admin.command("ping")
        return jsonify({
            "status": "success",
            "message": "Flask connected to MongoDB",
            "database": db.name
        }), 200
    except Exception:
        app.logger.exception("MongoDB connection failed")
        return jsonify({
            "status": "error",
            "message": "Database connection failed"
        }), 503


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "False").lower() == "true",
            port=5000)
