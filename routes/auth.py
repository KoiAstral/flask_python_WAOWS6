from flask import Blueprint, request, jsonify
from config.database import execute_query
import jwt
import datetime
from werkzeug.security import generate_password_hash, check_password_hash
import os
from dotenv import load_dotenv

load_dotenv()

auth_bp = Blueprint('auth', __name__)

SECRET_KEY = os.getenv("SECRET_KEY", "defaultsecret")


def token_required(f):
    def wrapper(*args, **kwargs):
        token = request.headers.get("Authorization")

        if not token:
            return jsonify({"message": "Token required"}), 401

        try:
            token = token.replace("Bearer ", "")
            data = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            request.user_id = data["user_id"]
        except:
            return jsonify({"message": "Invalid token"}), 401

        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper



@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    existing = execute_query(
        "SELECT * FROM users WHERE Email=%s",
        (email,), fetch_one=True
    )

    if existing:
        return jsonify({"message": "Email already registered"}), 400

    hashed_pw = generate_password_hash(password)

    result = execute_query(
        "INSERT INTO users (Email, Password, IsActive) VALUES (%s, %s, 1)",
        (email, hashed_pw), fetch_all=False
    )

    print(result)

    if result:
        return jsonify({"message": "User registered successfully"}), 201

    return jsonify({"message": "Failed to register, please try again later!"}), 500



@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    user = execute_query(
        "SELECT * FROM users WHERE Email=%s",
        (email,), fetch_one=True
    )

    if not user:
        return jsonify({"message": "User not found"}), 404

    if not check_password_hash(user["Password"], password):
        return jsonify({"message": "Incorrect password"}), 401

    token = jwt.encode(
        {
            "user_id": user["UserId"],
            "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=2)
        },
        SECRET_KEY,
        algorithm="HS256"
    )

    return jsonify({"token": token}), 200


# ---------------------------
# PROTECTED ENDPOINT
# ---------------------------
@auth_bp.route('/protected', methods=['GET'])
@token_required
def protected():
    return jsonify({"message": "Success!"})
