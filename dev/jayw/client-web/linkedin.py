from flask import Flask, render_template, redirect, url_for, session
from flask_dance.contrib.linkedin import make_linkedin_blueprint, linkedin

app = Flask(__name__)
app.secret_key = 'supersekrit'  # Replace with a strong secret key

linkedin_bp = make_linkedin_blueprint(
    client_id='868p9dqdalsjzv',
    client_secret='RYeolG2JS0JEMNy8',
    scope='r_basicprofile'
)

app.register_blueprint(linkedin_bp, url_prefix='/oauth/linkedin')

@app.route('/')
def index():
    if linkedin.authorized:
        resp = linkedin.get('/v2/me')
        if resp.ok:
            user = resp.json()
            return render_template('home.html', user=user)
    return render_template('login.html')


from flask import Flask, render_template, redirect, url_for, session
from flask_dance.contrib.linkedin import make_linkedin, linkedin

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Replace with a strong secret key

linkedin_bp = make_linkedin(
    client_id='your_linkedin_client_id',
    client_secret='your_linkedin_client_secret',
    redirect_uri='http://localhost:5000/oauth/linkedin/callback',  # Replace with your actual redirect URI
    scope='r_basicprofile'
)

app.register_blueprint(linkedin_bp, url_prefix='/oauth/linkedin')

@app.route('/')
def index():
    if linkedin.authorized:
        resp = linkedin.get('/v2/me')
        if resp.ok:
            user = resp.json()
            return render_template('home.html', user=user)
    return render_template('login.html')
