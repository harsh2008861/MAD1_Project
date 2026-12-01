#This is the main python file which will act like the server also 
#importing the important framework Flask from python 
from flask import Flask, render_template, request, url_for, redirect,session
from models import *

#defining the flask app object 
app = Flask(__name__)
# configuring the sql_alchemy with the flask app
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///my_data.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False  

# Setting the secret key for the session 
app.secret_key = "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08"

# initilizing the database from models.py file 
db.init_app(app)



# The first decor that is referring to the templates folder and rendering the index.html (the first impression)
@app.route('/')
def main():
	return render_template("index.html")



# Getting into the admin ... 
# admin login page redirection 
@app.route('/admin/login', methods=['GET','POST'])
def admin_login():
	# getting the values from the admin login form 
	if request.method == 'POST':

		if request.form.get('action') == 'submit_login':
			u_name = request.form.get('username').strip()
			key = request.form.get('password').strip()

		# checking the credentials and logging in the users 
		users = Admin.query.all()
		for i in users:
			if ((i.user_id == u_name) and (i.password == key)):
				session["admin_id"] = i.user_id
				return redirect(url_for("admin_dashboard"))
				# return render_template('admin_dashboard.html', name=u_name)
		return 'invalid credentials', 401

	# if form not submitted show this page 
	return render_template("admin_login.html")


# forwarding user if the login credentials at admin_login page are correct 
@app.route("/admin/dashboard", methods=['GET','POST'])
def admin_dashboard():
	if "admin_id" not in session:
		return redirect(url_for("admin_login"))

	current_user = session["admin_id"]
	return render_template("admin_dashboard.html",ind=current_user)



# logout feature for the admin 
@app.route("/admin_logout")
def admin_logout():
	session.pop("admin_id",None)
	return redirect(url_for("admin_login"))












@app.route("/examiner/login")
def examiner_login():
	return f'This is examiner login page'

@app.route("/students/login")
def student_login():
	return f'This is students login page'






















# running the app whenever the file is executed 
if __name__ == "__main__":

	# creating all the database files in local storage
	with app.app_context():
		db.create_all()
		# checking if admin credentials are present if not present then create the new one 
		cred = db.session.get(Admin,"admin")
		if not cred:
			admin = Admin(user_id="admin", password="admin")
			db.session.add(admin)
			db.session.commit()

	#running the application 
	app.run(debug=True)


