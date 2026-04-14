from flask import Blueprint, request, jsonify
from app.recommender import (
    collaborative_filtering,
    get_items_by_ids,
    get_popular_items
)
from app.cache import redis_client
import json

recommendation_bp = Blueprint('recommendation_bp', __name__)

@recommendation_bp.route('/recommendations', methods=['GET'])
def get_recommendations():
    user_id = int(request.args.get('user_id'))

    cache_key = f"user:{user_id}:recommendations"

    cached_data = redis_client.get(cache_key)

    if cached_data:
        print("⚡ Returning from cache")
        return jsonify(json.loads(cached_data)), 200

    print("🐢 Computing recommendations...")

    item_ids = collaborative_filtering(user_id)

    if not item_ids:
        item_ids = get_popular_items()

    items = get_items_by_ids(item_ids)

    redis_client.setex(
        cache_key,
        300,
        json.dumps(items)
    )

    return jsonify(items), 200