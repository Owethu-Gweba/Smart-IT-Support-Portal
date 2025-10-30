# app/__init__.py
from flask import Flask
from flask_mail import Mail
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

# Initialize extensions here
db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'main.login'
login_manager.login_message = 'Please log in to access this page.'
mail = Mail()

def create_app():
    app = Flask(__name__)

    # app configurations
    app.config.from_object('config.Config')

    # Uncomment these lines if enabling email functionality
    # app.config.update(
    #     MAIL_SERVER='smtp.gmail.com',
    #     MAIL_PORT=587,
    #     MAIL_USE_TLS=True,
    #     MAIL_USERNAME='your_email@gmail.com',
    #     MAIL_PASSWORD='your_app_password'
    # )
    
    @login_manager.user_loader
    def load_user(user_id):
        # Since you're using sessions, not Flask-Login's user objects,
        # we'll return None here to prevent errors
        return None

    # initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)

    # register blueprints
    from .routes.routes import bp as main 
    app.register_blueprint(main)

    return app