# Buat file test.py
from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return 'Hello, WAOW Season 6!'

if __name__ == '__main__':
    app.run(debug=True)