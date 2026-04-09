from flask import Flask

def create_app():
    app = Flask(__name__)

    from app.routes.user_routes import user_bp
    from app.routes.item_routes import item_bp
    from app.routes.event_routes import event_bp
    from app.routes.recommendation_routes import recommendation_bp

    app.register_blueprint(event_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(item_bp)
    app.register_blueprint(recommendation_bp)

    return app