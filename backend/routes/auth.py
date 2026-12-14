from werkzeug.security import check_password_hash
from flask_jwt_extended import create_access_token
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash
from psycopg.errors import UniqueViolation
from db import get_db_connection

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    # 1. Validate input
    if not name or not email or not password:
        return jsonify({
            "error": "All fields are required"
        }), 400

    if len(name) > 100 or len(email) > 255 or "@" not in email:
        return jsonify({
            "error": "Invalid name or email"
        }), 400

    if len(password) < 8:
        return jsonify({
            "error": "Password must be at least 8 characters"
        }), 400

    # 2. Hash password
    password_hash = generate_password_hash(password)

    # 3. Save user to database
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO users (name, email, password_hash)
                    VALUES (%s, %s, %s)
                    RETURNING id, name, email;
                """, (name, email, password_hash))

                user = cur.fetchone()

    except UniqueViolation:
        return jsonify({
            "error": "Email already registered"
        }), 409

    # 4. Return successful response
    return jsonify({
        "message": "Registration successful",
        "user": user
    }), 201
    
@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    email = data.get("email", "")
    password = data.get("password", "")

    # 1. Validate input
    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({"error": "Invalid input"}), 400

    email = email.strip().lower()

    if not email or not password:
        return jsonify({
            "error": "Email and password are required"
        }), 400

    # 2. Find user in database
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, name, email, password_hash
                FROM users
                WHERE email = %s;
            """, (email,))

            user = cur.fetchone()

    # 3. Verify password
    if not user or not check_password_hash(
        user["password_hash"], password
    ):
        return jsonify({
            "error": "Invalid email or password"
        }), 401

    # 4. Generate JWT
    access_token = create_access_token(
        identity=str(user["id"])
    )

    # 5. Return successful response
    return jsonify({
        "message": "Login successful",
        "access_token": access_token,
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"]
        }
    }), 200
    
@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_current_user():
    user_id = int(get_jwt_identity())

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, name, email
                FROM users
                WHERE id = %s;
            """, (user_id,))

            user = cur.fetchone()

    if not user:
        return jsonify({
            "error": "User not found"
        }), 404

    return jsonify({"user": user}), 200