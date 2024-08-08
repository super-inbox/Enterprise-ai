import os
from flask import Flask, redirect, url_for
from flask_dance.contrib.linkedin import make_linkedin_blueprint, linkedin

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "supersekrit")
app.config["LINKEDIN_OAUTH_CLIENT_ID"] = '868p9dqdalsjzv'
app.config["LINKEDIN_OAUTH_CLIENT_SECRET"] = 'RYeolG2JS0JEMNy8'

# Specify the redirect URL
redirect_url = "http://localhost:5000/linkedin/authorized"

linkedin_bp = make_linkedin_blueprint(
    client_id=app.config["LINKEDIN_OAUTH_CLIENT_ID"],
    client_secret=app.config["LINKEDIN_OAUTH_CLIENT_SECRET"],
    scope=["r_liteprofile", "r_emailaddress"],
    redirect_url=redirect_url
)

app.register_blueprint(linkedin_bp, url_prefix="/login")

@app.route("/")
def home():
    if not linkedin.authorized:
        return redirect(url_for("linkedin.login"))
    resp = linkedin.get("v2/me")
    assert resp.ok
    return "You are {first} {last}".format(**resp.json())

@app.route("/linkedin/authorized")
def linkedin_authorized():
    if not linkedin.authorized:
        return redirect(url_for("linkedin.login"))
    resp = linkedin.get("v2/me")
    if resp.ok:
        return "Logged in as: " + resp.json()["localizedFirstName"]
    return "Failed to fetch user info."

if __name__ == "__main__":
    os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'  # For development only
    app.run(debug=True)