from flask import Flask, redirect, url_for, render_template
from flask_dance.contrib.linkedin import make_linkedin_blueprint, linkedin

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Change this to a random secret key

# Create a LinkedIn blueprint
linkedin_bp = make_linkedin_blueprint(
    client_id='868p9dqdalsjzv',
    client_secret='RYeolG2JS0JEMNy8',
    redirect_to='linkedin_login'
)

app.register_blueprint(linkedin_bp, url_prefix='/auth')

@app.route('/')
def index():
    return render_template("index.html") #"This is the index!"

@app.route('/login')
def login():
    return redirect(url_for('linkedin.login'))

@app.route('/auth/linkedin/callback')
def linkedin_login():
    if not linkedin.authorized:
        return 'You are not authorized to view this page.'
    resp = linkedin.get('v2/me')
    return f'Logged in as: {resp.json()["localizedFirstName"]} {resp.json()["localizedLastName"]}'

if __name__ == '__main__':
    app.run(debug=True)