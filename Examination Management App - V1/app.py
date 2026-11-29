#This is the main python file which will act like the server also 
#importing the important framework Flask from python 
from flask import Flask, render_template, requests, url_for, redirect


#defining the flask app object 
app = Flask(__name__)




# The first decor that is referring to the templates folder and rendering the index.html (the first impression)
@app.route('/')
def main():
	return render_template("index.html")



























if __name__ == "__main__":
	app.run(debug=True)
