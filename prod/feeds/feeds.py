from flask import Flask, Blueprint, render_template, redirect, url_for

feeds_bp = Blueprint('feeds_bp', __name__)

@feeds_bp.route('/feeds')
def feeds():
    # Here you would typically fetch user feeds from LinkedIn API
    # For demonstration, we'll use static data.
    posts = [
        {"title": "Post 1", "content": "This is the content of post 1."},
        {"title": "Post 2", "content": "This is the content of post 2."},
        {"title": "Post 3", "content": "This is the content of post 3."},
    ]
    return render_template('feeds.html', feeds=posts)