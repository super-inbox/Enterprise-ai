from flask import Flask, Blueprint, render_template, redirect, url_for

feeds_bp = Blueprint('feeds_bp', __name__)

@feeds_bp.route('/feeds')
def feeds():
    # Here you would typically fetch user feeds from LinkedIn API
    # For demonstration, we'll use static data.
    user_feeds = [
    {
        "type": "article",
        "title": "Breaking News: Earthquake hits California",
        "content": "A powerful earthquake struck California, causing widespread damage and power outages.",
        "image_url": "static/images/nvidia.jpg",
        "publisher": "New York Times",
        "publisher_logo": "static/images/rss_feeds.png",
        "link": "https://example.com/article1"
    },
    {
    "type": "event",
    "event_title": "These Once Red-Hot Stocks Are Struggling As ‘AI Tourists’ Sell",
    "image_url": "static/images/nvidia.jpg",
    "articles": [
        {
            "title": "Big Tech Battles On AI, Here’s The Winner",
            "content": "Content for event article 1.",
            "publisher": "Washington post",
            "publisher_logo": "static/images/rss_feeds.png",
            "link": "https://example.com/event_article1"
        },
        {
            "title": "Nvidia, Super Micro Computer lead AI trade carnage",
            "content": "Content for event article 2.",
            "publisher": "Forbes",
            "publisher_logo": "static/images/rss_feeds.png",
            "link": "https://example.com/event_article2"
        },
        {
            "title": "Tech sector pullback: Is now the time to buy?",
            "content": "Content for event article 3.",
            "publisher": "CNN",
            "publisher_logo": "static/images/rss_feeds.png",
            "link": "https://example.com/event_article3"
        }
    ]
},
    {
        "type": "article",
        "title": "Tech giant announces major acquisition ",
        "content": "A leading tech company has announced plans to acquire a smaller competitor in a multi-billion dollar deal.",
        "image_url": "static/images/nvidia.jpg",
        "publisher": "Fox",
        "publisher_logo": "static/images/rss_feeds.png",
        "link": "https://example.com/article2"
    },
    {
        "type": "article",
        "title": "Stock market rallies after strong earnings reports",
        "content": "The stock market surged higher as several major companies reported better-than-expected quarterly earnings.",
        "image_url": "static/images/nvidia.jpg",
        "publisher": "the Verge",
        "publisher_logo": "static/images/rss_feeds.png",
        "link": "https://example.com/article3"
    }]
    return render_template('feeds.html', feeds=user_feeds)