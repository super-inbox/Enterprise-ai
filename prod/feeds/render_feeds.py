from flask import Flask, render_template, redirect, url_for
from flask_debugtoolbar import DebugToolbarExtension

app = Flask(__name__)
debug_toolbar = DebugToolbarExtension(app) 

app.config['DEBUG_TB_INTERCEPT_REDIRECTS'] = False

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/feeds')
def page2():
    data = {'name': 'John Doe', 'age': 30}  # Sample data
    return render_template('feeds.html', data=data)

if __name__ == '__main__':
    app.run(debug=True)