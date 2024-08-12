import os
import os

from flask import Flask, render_template
from flask_session import Session
from auth import auth as auth_blueprint
from feeds import feeds_bp

from flask_debugtoolbar import DebugToolbarExtension

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "supersekrit")

toolbar = DebugToolbarExtension(app)

app.config['SESSION_TYPE'] = os.getenv('SESSION_TYPE', 'filesystem')
Session(app)

# Register blueprints
app.register_blueprint(feeds_bp)
app.register_blueprint(auth_blueprint)


@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)