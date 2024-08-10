from flask import Flask, Blueprint, render_template, redirect, url_for

feeds_bp = Blueprint('feeds_bp', __name__)

@feeds_bp.route('/feeds')
def feeds():
    # Here you would typically fetch user feeds from LinkedIn API
    # For demonstration, we'll use static data.
    user_feeds = [
    {
        "title": "Breaking News: Earthquake hits California",
        "content": "A powerful earthquake struck California, causing widespread damage and power outages.",
        "image_url": "static/images/nvidia.jpg",
        "publisher": "Publisher 1",
        "publisher_logo": "static/images/rss_feeds.png",
        "link": "https://example.com/article1"
    },
    {
        "title": "Tech giant announces major acquisition ",
        "content": "A leading tech company has announced plans to acquire a smaller competitor in a multi-billion dollar deal.",
        "image_url": "static/images/nvidia.jpg",
        "publisher": "Publisher 2",
        "publisher_logo": "static/images/rss_feeds.png",
        "link": "https://example.com/article2"
    },
    {
        "title": "Stock market rallies after strong earnings reports",
        "content": "The stock market surged higher as several major companies reported better-than-expected quarterly earnings.",
        "image_url": "static/images/nvidia.jpg",
        "publisher": "Publisher 3",
        "publisher_logo": "static/images/rss_feeds.png",
        "link": "https://example.com/article3"
    }]
    return render_template('feeds.html', feeds=user_feeds)