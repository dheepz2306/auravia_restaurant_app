import os
import logging
from flask import Flask, render_template
from flask_login import LoginManager
from sqlalchemy.exc import SQLAlchemyError

from config import Config
from models import db, User, Admin

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("auravia")


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure upload folder exists (safe no-op if it already exists or the
    # filesystem is read-only/ephemeral on the host platform)
    try:
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    except OSError as exc:
        logger.warning("Could not create upload folder: %s", exc)

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = "login"
    login_manager.login_message = "Please log in to continue."
    login_manager.login_message_category = "warning"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(composite_id):
        """Composite id like 'user-3' or 'admin-1' lets one LoginManager
        serve both customer and admin sessions."""
        try:
            role, raw_id = composite_id.split("-", 1)
        except ValueError:
            return None
        try:
            if role == "user":
                return User.query.get(int(raw_id))
            if role == "admin":
                return Admin.query.get(int(raw_id))
        except SQLAlchemyError:
            db.session.rollback()
            logger.exception("DB error while loading user session")
        return None

    # Register all routes (controllers)
    from routes import register_routes
    register_routes(app)

    # Make restaurant info + cart count available in every template
    @app.context_processor
    def inject_globals():
        from flask_login import current_user
        cart_count = 0
        try:
            if current_user.is_authenticated and composite_role(current_user) == "user":
                from models import Cart
                cart_count = sum(c.quantity for c in Cart.query.filter_by(user_id=current_user.id).all())
        except SQLAlchemyError:
            db.session.rollback()
            cart_count = 0
        return dict(
            RESTAURANT_NAME=app.config["RESTAURANT_NAME"],
            RESTAURANT_TAGLINE=app.config["RESTAURANT_TAGLINE"],
            RESTAURANT_PHONE=app.config["RESTAURANT_PHONE"],
            RESTAURANT_EMAIL=app.config["RESTAURANT_EMAIL"],
            RESTAURANT_ADDRESS=app.config["RESTAURANT_ADDRESS"],
            cart_count=cart_count,
        )

    def composite_role(user_obj):
        return "user" if isinstance(user_obj, User) else "admin"

    # ---- Always release DB connections back to the pool ----
    @app.teardown_appcontext
    def shutdown_session(exception=None):
        db.session.remove()

    # ---- Global safety net so a DB hiccup never surfaces a raw 500 ----
    @app.errorhandler(SQLAlchemyError)
    def handle_db_error(exc):
        db.session.rollback()
        logger.exception("Unhandled database error")
        return render_template("500.html"), 500

    return app


app = create_app()

if __name__ == "__main__":
    # Local development only. In production, Gunicorn imports `app` directly
    # (see Procfile) and PORT/host binding is handled by the platform.
    debug_mode = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=debug_mode, host="0.0.0.0", port=port)

