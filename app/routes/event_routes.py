from flask import Blueprint, request, jsonify
from app.db import get_db_connection
from app.tasks import generate_recommendations_task

event_bp = Blueprint('event_bp', __name__)

VALID_EVENTS = {"click", "watch", "like", "skip", "share"}

@event_bp.route('/track-event', methods=['POST'])
def track_event():
    data = request.get_json()

    user_id = data.get('user_id')
    item_id = data.get('item_id')
    event_type = data.get('event_type')

    VALID_EVENTS = {"click", "watch", "like", "skip", "share"}

    if event_type not in VALID_EVENTS:
        return jsonify({"error": "Invalid event type"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO interactions (user_id, item_id, event_type) VALUES (%s, %s, %s)",
        (user_id, item_id, event_type)
    )

    conn.commit()
    cursor.close()
    conn.close()

    generate_recommendations_task.delay(user_id)

    return jsonify({
        "message": "Event tracked successfully",
        "status": "Recommendation update scheduled"
    }), 201