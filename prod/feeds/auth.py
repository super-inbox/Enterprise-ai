import os
from flask import Blueprint, redirect, url_for, session, request
from flask_oauthlib.client import OAuth

auth = Blueprint('auth', __name__)
oauth = OAuth(auth)

auth.secret_key = os.environ.get("FLASK_SECRET_KEY", "supersekrit")
auth.config = {
    'LINKEDIN_CLIENT_ID': os.environ.get('LINKEDIN_CLIENT_ID', '868p9dqdalsjzv'),
    'LINKEDIN_CLIENT_SECRET': os.environ.get('LINKEDIN_CLIENT_SECRET', 'RYeolG2JS0JEMNy8'),
    'LINKEDIN_REDIRECT_URI': os.environ.get('LINKEDIN_REDIRECT_URI', "http://localhost:5000/callback")
}

linkedin = oauth.remote_app(
    'linkedin',
    consumer_key=auth.config['LINKEDIN_CLIENT_ID'],
    consumer_secret=auth.config['LINKEDIN_CLIENT_SECRET'],
    request_token_params={
        'scope': 'r_liteprofile r_emailaddress',
    },
    base_url='https://api.linkedin.com/v2/',
    request_token_url=None,
    access_token_method='POST',
    access_token_url='https://www.linkedin.com/oauth/v2/accessToken',
    authorize_url='https://www.linkedin.com/oauth/v2/authorization',
)

@auth.route('/login')
def login():
    redirect_uri = auth.config['LINKEDIN_REDIRECT_URI']
    return linkedin.authorize(callback=redirect_uri)

@auth.route('/callback')
def callback():
    response = linkedin.authorized_response()
    if response is None or 'access_token' not in response:
        return 'Access denied: reason={} error={}'.format(
            request.args['error_reason'],
            request.args['error_description']
        )
    
    session['linkedin_token'] = (response['access_token'], '')
    return redirect(url_for('feeds.feeds'))

@linkedin.tokengetter
def get_linkedin_oauth_token():
    return session.get('linkedin_token')