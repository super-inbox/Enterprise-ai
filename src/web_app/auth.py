import os
import ssl
from flask import Blueprint, redirect, url_for, session, request
from flask_oauthlib.client import OAuth
from urllib.request import build_opener, HTTPSHandler

auth = Blueprint('auth', __name__)
oauth = OAuth(auth)

auth.secret_key = os.environ.get("FLASK_SECRET_KEY", "supersekrit")
auth.config = {
    'LINKEDIN_CLIENT_ID': os.environ.get('LINKEDIN_CLIENT_ID', '868p9dqdalsjzv'),
    'LINKEDIN_CLIENT_SECRET': os.environ.get('LINKEDIN_CLIENT_SECRET', 'RYeolG2JS0JEMNy8'),
    'LINKEDIN_REDIRECT_URI': os.environ.get('LINKEDIN_REDIRECT_URI', "https://superinbox-e6f4b8hsfwfzg3eu.eastus-01.azurewebsites.net/callback")
}

linkedin = oauth.remote_app(
    'linkedin',
    consumer_key=auth.config['LINKEDIN_CLIENT_ID'],
    consumer_secret=auth.config['LINKEDIN_CLIENT_SECRET'],
    request_token_params={
        'scope': 'openid profile email w_member_social',
    },
    base_url='https://api.linkedin.com/v2/',
    request_token_url=None,
    access_token_method='POST',
    access_token_url='https://www.linkedin.com/oauth/v2/accessToken',
    authorize_url='https://www.linkedin.com/oauth/v2/authorization',
)

# Disable SSL certificate verification
ssl_context = ssl._create_unverified_context()
opener = build_opener(HTTPSHandler(context=ssl_context))
linkedin.http = opener

@auth.route('/login')
def login():
    redirect_uri = auth.config['LINKEDIN_REDIRECT_URI']
    return linkedin.authorize(callback=redirect_uri)

@auth.route('/callback')
def callback():
    response = linkedin.authorized_response()
    error_reason = request.args.get('error_reason', 'Unknown error')
    error_description = request.args.get('error_description', 'No description provided')
    if response is None or 'access_token' not in response:
        return 'Access denied: reason={} error={}'.format(
            error_reason,
            error_description
        )
    
    session['linkedin_token'] = (response['access_token'], '')
    return redirect(url_for('feeds_bp.feeds'))

@linkedin.tokengetter
def get_linkedin_oauth_token():
    return session.get('linkedin_token')