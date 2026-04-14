import json
from app.celery_app import celery
from app.recommender import (
    collaborative_filtering,
    get_items_by_ids,
    get_popular_items
)
from app.cache import redis_client


@celery.task(name="app.tasks.generate_recommendations_task")
def generate_recommendations_task(user_id):
    """Background task to compute and cache recommendations."""
    cache_key = f"user:{user_id}:recommendations"

    print(f"🔄 Generating recommendations for User {user_id}")

    item_ids = collaborative_filtering(user_id)

    if not item_ids:
        item_ids = get_popular_items()

    items = get_items_by_ids(item_ids)

    redis_client.setex(
        cache_key,
        300,
        json.dumps(items)
    )

    print(f"✅ Recommendations cached for User {user_id}")

    return items