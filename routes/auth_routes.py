from flask import Blueprint, request, jsonify, session
from werkzeug.security import check_password_hash
from models import User
from database import db
from extensions import db, bcrypt

auth_bp = Blueprint('auth_bp', __name__)

@auth_bp.route("/signup", methods=["POST"])
def signup():
    data = request.json

    if User.query.filter_by(email=data["email"]).first():
        return jsonify({"success": False, "message": "Email already exists"}), 400

    hashed_pw = bcrypt.generate_password_hash(data["password"]).decode("utf-8")

    user = User(
        name=data["name"],
        email=data["email"],
        password=hashed_pw,
        role=data["role"]
    )

    db.session.add(user)
    db.session.commit()

    return jsonify({"success": True, "message": "Signup successful"})

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    user = User.query.filter_by(email=email).first()

    if not user:
        return jsonify(success=False, message="User not found"), 404

    if not bcrypt.check_password_hash(user.password, password):
        return jsonify(success=False, message="Invalid credentials"), 401
    
    session['user_id'] = user.id
    session['role'] = user.role

    return jsonify(success=True, role=user.role, email=user.email)

@auth_bp.route("/debug/users", methods=["GET"])
def debug_users():
    users = User.query.all()
    return [
        {
            "email": u.email,
            "role": u.role
        }
        for u in users
    ]

@auth_bp.route('/users/count', methods=['GET'])
def user_count():
    count = User.query.count()
    return jsonify(total_users=count)

@auth_bp.route('/users', methods=['GET'])
def get_users():
    

    users = User.query.all()

    users_list = []
    for u in users:
        users_list.append({
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "role": u.role
        })

    return jsonify(users_list)