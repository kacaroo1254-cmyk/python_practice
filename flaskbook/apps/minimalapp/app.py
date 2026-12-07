from flask import Flask

app = Flask(__name__)
@app.route('/')
def index():
    return "Hello World"

@app.route('/about')
def about():
    return "This is about"

@app.route('/about2')
def about2():
    return "This is about2"

if __name__ == '__main__':
    app.run(debug=True, port=5000)
