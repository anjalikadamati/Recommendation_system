from flask import Blueprint, request, jsonify
from app.db import get_db_connection

item_bp = Blueprint('item_bp', __name__)

@item_bp.route('/items', methods=['POST'])
def add_item():
    data = request.get_json()

    title = data.get('title')
    category = data.get('category')
    description = data.get('description')

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO items (title, category, description) VALUES (%s, %s, %s)",
        (title, category, description)
    )

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"message": "Item added successfully"}), 201


@item_bp.route('/items', methods=['GET'])
def get_items():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM items")
    items = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(items), 200