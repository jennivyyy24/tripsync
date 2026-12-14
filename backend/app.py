import os
from datetime import timedelta
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv
from routes.auth import auth_bp
from routes.trips import trips_bp
from routes.places import places_bp
from routes.proposals import proposals_bp
from routes.votes import votes_bp
from routes.itineraries import itineraries_bp

load_dotenv()

app = Flask(__name__)

# CORS configuration
allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://localhost:4173"
    ).split(",")
    if origin.strip()
]

CORS(app, origins=allowed_origins)

# JWT configuration
app.config["JWT_SECRET_KEY"] = os.environ["JWT_SECRET_KEY"]
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=2)

jwt = JWTManager(app)

# Register Blueprints
app.register_blueprint(auth_bp, url_prefix="/api/auth")
app.register_blueprint(trips_bp, url_prefix="/api/trips")
app.register_blueprint(places_bp, url_prefix="/api/places")
app.register_blueprint(proposals_bp, url_prefix="/api/proposals")
app.register_blueprint(votes_bp, url_prefix="/api/votes")
app.register_blueprint(itineraries_bp, url_prefix="/api/itineraries")

@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "Welcome to TripSync API!"})


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "message": "TripSync backend is running"
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "false").lower() == "true"
    )
    
