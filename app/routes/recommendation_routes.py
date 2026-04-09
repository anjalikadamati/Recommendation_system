from flask import Blueprint, request, jsonify
from app.recommender import (
    collaborative_filtering,
    get_items_by_ids,
    get_popular_items
)

recommendation_bp = Blueprint('recommendation_bp', __name__)

@recommendation_bp.route('/recommendations', methods=['GET'])
def get_recommendations():
    user_id = int(request.args.get('user_id'))
    item_ids = collaborative_filtering(user_id)
    if not item_ids:
        item_ids = get_popular_items()

    items = get_items_by_ids(item_ids)

    return jsonify(items), 200