import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from app.db import get_db_connection


def get_interaction_data():
    conn = get_db_connection()
    
    query = """
    SELECT user_id, item_id,
    CASE 
        WHEN event_type = 'like' THEN 3
        WHEN event_type = 'watch' THEN 2
        WHEN event_type = 'click' THEN 1
        ELSE 0
    END as score
    FROM interactions
    """

    df = pd.read_sql(query, conn)
    conn.close()
    
    return df


def collaborative_filtering(user_id):
    df = get_interaction_data()

    if df.empty or user_id not in df['user_id'].values:
        return []

    user_item_matrix = df.pivot_table(
        index='user_id',
        columns='item_id',
        values='score',
        fill_value=0
    )

    similarity = cosine_similarity(user_item_matrix)

    similarity_df = pd.DataFrame(
        similarity,
        index=user_item_matrix.index,
        columns=user_item_matrix.index
    )

    similar_users = similarity_df[user_id].sort_values(ascending=False)[1:4]

    user_items = set(user_item_matrix.loc[user_id][user_item_matrix.loc[user_id] > 0].index)

    scores = {}

    for sim_user, sim_score in similar_users.items():
        items = user_item_matrix.loc[sim_user]

        for item_id, value in items.items():
            if value > 0 and item_id not in user_items:
                if item_id not in scores:
                    scores[item_id] = 0
                scores[item_id] += sim_score * value

    sorted_items = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    recommended_item_ids = [item[0] for item in sorted_items]

    return recommended_item_ids


def get_popular_items(limit=5):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT item_id, COUNT(*) as score
        FROM interactions
        GROUP BY item_id
        ORDER BY score DESC
        LIMIT %s
    """, (limit,))

    results = cursor.fetchall()

    cursor.close()
    conn.close()

    return [row[0] for row in results]


def get_items_by_ids(item_ids):
    if not item_ids:
        return []

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    format_strings = ','.join(['%s'] * len(item_ids))

    cursor.execute(
        f"SELECT * FROM items WHERE id IN ({format_strings})",
        tuple(item_ids)
    )

    results = cursor.fetchall()

    for item in results:
        if 'created_at' in item and item['created_at']:
            item['created_at'] = item['created_at'].isoformat()

    cursor.close()
    conn.close()

    return results