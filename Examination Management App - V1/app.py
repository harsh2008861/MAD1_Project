#This is the main python file which will act like the server also 
#importing the important framework Flask from python 
from flask import Flask, render_template, request, url_for, redirect, session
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



#  admin section ... 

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
		# return 'invalid credentials', 401
		# return redirect(url_for('admin_login'),error=f'Invalid User Credentials')
	return render_template("admin_login.html", error='Invalid Credentials')



# forwarding user if the login credentials at admin_login page are correct 
# admin dashboard 
@app.route("/admin/dashboard", methods=['GET','POST'])
def admin_dashboard():
	if "admin_id" not in session:
		return redirect(url_for("admin_login"))


	# fetching the course table, examination table,  students table, examiner table 
	stu = Student.query.all()
	cou = Course.query.all()
	examiner = Examiner.query.all()
	exams = Examination.query.all()
	totals = [len(cou),len(stu),len(examiner),len(exams)]
	return render_template("admin_dashboard.html",student_table=stu,course_table=cou,exam_table=exams,examiner_table=examiner,total=totals)



# logout feature for the admin 
@app.route("/admin_logout")
def admin_logout():
	session.pop("admin_id")
	return redirect(url_for("admin_login"))



# admin course Implementation 
@app.route("/admin/dashboard/courses" , methods=['GET','POST'])
def admin_courses():

	course = Course.query.all()
	total = len(course)
	return render_template('admin_course.html',course_table=course,total=total)


# course addition by admin 
@app.route("/admin/dashboard/courses/add", methods=['GET','POST'])
def admin_courses_add():
	# checking if the form is submitted
	if request.method == "POST":
		code = request.form['code']
		name = request.form['name']
		desc = request.form['description']
		status = request.form['status']

		code = code.upper()
		name = name.title()
		# checking if course is already available in the database 
		one = Course.query.filter_by(code=code).first()
		two = Course.query.filter_by(name=name).first()

		if one or two:
			# return redirect(url_for('admin_courses_add',msg='failure'))
			return f'Already Exist'

		else:
		# adding the course 
			new_obj = Course(code=code.upper(),name=name.title(),description=desc.lower(),status=status)
			db.session.add(new_obj)
			db.session.commit()
			# redirecting and returning a success message 
			return redirect(url_for('admin_courses_add'))

	# rendering the add course page 
	return render_template('admin_course_add.html')


# admin course edit and delete
@app.route("/admin/dashboard/courses/edit/<id>",methods=['GET','POST'])
def admin_courses_edit(id):
	# getting the details of row using the id 
	if request.method == 'POST':
		course = db.session.get(Course,id)
		item = request.form.items()
		for key,value in item:
			if value.strip() != "":
				setattr(course,key,value.strip())
		# commiting the changes		
		db.session.commit()
		# redirect to the same page with refresh look 
		return redirect(url_for('admin_courses'))
	# fof get method return this 
	course = db.session.get(Course,id)
	return render_template('admin_course_edit.html',id=id,course=course)


		
		
		
		
	
# deleting the course on click 
@app.route("/admin/dashboard/courses/del/<id>",methods=['GET','POST'])
def admin_courses_delete(id):
	# find and delete the course 
	course = db.session.get(Course,id)
	db.session.delete(course)
	db.session.commit()
	# return to the same page with refreshed data
	return redirect(url_for('admin_courses'))



# admin exams inplementation 
@app.route("/admin/dashboard/exams",methods=['GET','POST'])
def admin_exams():

	exams = Examination.query.all()
	total = len(exams)
	return render_template('admin_exams.html',exam_table=exams,total=total)


# adding new examination 
@app.route("/admin/dashboard/exams/add", methods=['GET','POST'])
def admin_exams_add():
	if request.method == 'POST':
		course_id = request.form['course_id']
		name = request.form['name']
		type = request.form['type']
		duration = request.form['duration']
		max_mark = request.form['max_mark']
		status = request.form['status']
		exam_date = request.form['exam_date']

		# checking the uniqueness
		name = name.upper()
		duration = str(duration) + 'hrs'
		exam_date = date.fromisoformat(exam_date)
		fil = Examination.query.filter_by(name=name).first()
		if fil:
			return f'Name `{name}` already exist'
		else:
			db.session.add(Examination(course_id=course_id.upper(),name=name,type=type.upper(),duration=duration,max_mark=max_mark,status=status.title(),exam_date=exam_date))
			db.session.commit()
			return redirect(url_for('admin_exams_add'))

	# for get method 
	course = Course.query.all()
	return render_template('admin_exams_add.html',course=course)



# deleting the exams on select
@app.route("/admin/dashboard/exams/del/<id>", methods=['GET','POST'])
def admin_exams_delete(id):
	obj = db.session.get(Examination,id)
	db.session.delete(obj)
	db.session.commit()
	return redirect(url_for('admin_exams'))

# editing the exams details
@app.route("/admin/dashboard/exams/edit/<id>",methods=['GET','POST'])
def admin_exams_edit(id):

	if request.method == 'POST':
		exams = db.session.get(Examination,id)
		items = request.form.items()
		for key,value in items:
			if value.strip() != "":
				setattr(exams,key,value.strip())
		db.session.commit()
		return redirect(url_for('admin_exams'))
	
	exam_row = db.session.get(Examination,id)
	return render_template('admin_exams_edit.html',id=id,exam=exam_row)





# admin student Implementation
@app.route("/admin/dashboard/students", methods=['GET','POST'])
def admin_students():

	student = Student.query.all()
	total = len(student)
	return render_template('admin_students.html',student_table=student,total=total)




# student add in table 
@app.route("/admin/dashboard/students/add",methods=['GET','POST'])
def admin_students_add():
	# getting the form data
	if request.method == 'POST':

		name = request.form['name']
		course = request.form['course']
		email = request.form['email']
		number = request.form['number']
		username = request.form['username']
		password = request.form['password']
		status = request.form['status']

		# creating the object 
		db.session.add(Student(name=name,course=course,email=email,number=number,username=username,password=password,status=status))
		db.session.commit()
		# redirect to the same page 
		return redirect(url_for('admin_students_add'))

	course = Course.query.all()
	return render_template('admin_student_add.html',course=course)

# editing the student
@app.route("/admin/dashboard/students/edit/<id>", methods=['GET','POST'])
def admin_students_edit(id):
	if request.method == 'POST':
		student = db.session.get(Student,id)
		for key,value in request.form.items():
			if value.strip() != "":
				setattr(student,key,value.strip())
		db.session.commit()
		# return redirect(url_for('admin_students_edit',id=id))
		return redirect(url_for('admin_students'))

	student = Student.query.get(id)
	course = Course.query.all()
	return render_template('admin_student_edit.html',course=course,student=student,id=id)

# deleting the student 
@app.route("/admin/dashboard/students/del/<id>",methods=['GET','POST'])
def admin_students_del(id):

	obj = db.session.get(Student,id)
	db.session.delete(obj)
	db.session.commit()
	# returning to the same page 
	return redirect(url_for('admin_students'))






# admin examiner management 
@app.route("/admin/dashboard/examiners" , methods=['GET','POST'])
def admin_examiners():

	examiner = Examiner.query.all()
	total = len(examiner)
	return render_template('admin_examiners.html',examiner_table=examiner,total=total)
	
# adding the examiners
@app.route("/admin/dashboard/examiners/add" , methods=['GET','POST'])
def admin_examiners_add():

	if request.method == "POST":
		id = request.form['id']
		name = request.form['name']
		email = request.form['email']
		department = request.form['department']
		username = request.form['username']
		password = request.form['password']
		status = request.form['status']

		uni = Examiner.query.filter_by(email=email).first()
		uni2 = Examiner.query.filter_by(username=username).first()
		# checking if things already exist
		if uni or uni2:
			return f'Already exist'
		db.session.add(Examiner(id=id,name=name,email=email,department=department,username=username,password=password,status=status))
		db.session.commit()
		return redirect(url_for('admin_examiners_add'))
	return render_template('admin_examiner_add.html')


# deleting the examiner from the table on click 
@app.route("/admin/dashboard/examiners/del/<id>",methods=['GET','POST'])
def admin_examiners_del(id):
	del_examiner = db.session.get(Examiner,id)
	db.session.delete(del_examiner)
	db.session.commit()
	return redirect(url_for('admin_examiners'))
	

# editing the examiners detailss
@app.route("/admin/dashboard/examiners/edit/<id>",methods=['GET','POST'])
def admin_examiners_edit(id):
	if request.method == 'POST':
		examiner = Examiner.query.get(id)
		for key,value in request.form.items():
			if value.strip() != "":
				setattr(examiner,key,value)
		db.session.commit()
		return redirect(url_for('admin_examiners'))

	# rendre the form 
	examiner = Examiner.query.get(id)
	return render_template('admin_examiner_edit.html',examiner=examiner,id=id)
	













































# Examiner Section 

@app.route("/examiner/login", methods=['GET','POST'])
def examiner_login():
	# if form submitted
	if request.method == 'POST':
		username = request.form['username']
		password = request.form['password']

		# checking thsese credentials on the table 
		examin_row = Examiner.query.all()
		for i in examin_row:
			if (i.username == username) and (i.password == password):
				session['examiner_id'] = i.id
				return redirect(url_for('examiner_dashboard' , username=i.name))

	# for the get method return thid 
	return render_template('examiner_login.html')



# Examiner Resistration
@app.route("/examiner/register", methods=['GET','POST'])
def examiner_register():

	# checking if form submitted then store the information of the examiner 
	if request.method == 'POST':
		name = request.form['name']
		email = request.form['email']
		department = request.form['department']
		user_name = request.form['username']
		pass_key = request.form['password']
	
	# adding the data
		new_examin = Examiner(name=name,email=email,department=department,username=user_name,password=pass_key)
		db.session.add(new_examin)
		db.session.commit()
	#returning to the login page after registration done 
		return redirect(url_for('examiner_login'))

	# fot http get method set the register form page 
	return render_template('examiner_register_form.html')




@app.route('/examiner/dashboard/<username>')
def examiner_dashboard(username):
	# checking the presence of the session key
	if 'examiner_id' not in session:
		return redirect(url_for('examiner_login'))

	return render_template('examiner_dashboard.html',username=username)











# Students Section 


# student register if not have a username and password
@app.route('/students/register', methods=['GET','POST'])
def student_register():
	# checking if form is submitted 
	if request.method == 'POST':
		name = request.form['name']
		email = request.form['email']
		number = request.form['number']
		course = request.form['course']
		username = request.form['username']
		password = request.form.get('password')

	# Adding the details to the table 
		new_obj = Student(name=name, email=email, number=number, course=course ,username=username, password=password)
		db.session.add(new_obj)
		db.session.commit()
	# returning to the login page after register
		return redirect(url_for("student_login"))

# rendering the form page if the request is get method
	courses = Course.query.all()
	return render_template('student_register_form.html',courses=courses)





# Student login 
@app.route("/students/login", methods=['GET','POST'])
def student_login():

	# # checking if form is submittedi as student login 
	if request.method == 'POST':
		user_name = request.form['username']		
		pass_key = request.form['password']

	# 	# checking this userid and password for the students in list 
		students = Student.query.all()
		for i in students: 
			if (i.username == user_name) and (i.password == pass_key):
				session['student_id'] = i.id
				return redirect(url_for('student_dashboard',username=i.username, course=i.course, id=i.id))
		return f'Invalid user',404

	# # render this login page for http get method
	return render_template('student_login.html')




# Logout for the student
@app.route("/student_logout")
def student_logout():
	session.pop('student_id')
	return redirect(url_for('student_login'))




# Dashboard for the student 
@app.route('/students/dashboard/<username>/<id>',methods=['POST','GET'])
def student_dashboard(username,id):
	# checking if the user in session 
	if 'student_id' not in session:
		return redirect(url_for("student_login"))

	exam = Examination.query.all()
	return render_template('student_dashboard.html',exams=exam, username=username, id=id)


# exam dashboard for the student 
@app.route('/students/dashboard/<username>/<id>/exams')
def student_dashboard_exam(username,id):
	if request.method == 'GET':
		exam = Examination.query.all()
		return render_template("student_dashboard_exam.html",exams=exam,name=username,id=id)
		


# upcoming exam view tab open the rubriks
@app.route('/students/dashboard/<username>/<id>/<exam_id>')
def student_dashboard_rubrik(id,username,exam_id):

	# getting all the informations from the rubrik
	det = Exam_Rub.query.filter(Exam_Rub.exam_id == exam_id).first()
	return render_template('student_exam_more.html',details=det,id=id,username=username)











# Student profile for editing the name and password
@app.route("/student_profile/<id>", methods=['GET','POST'])
def student_profile(id):
	if 'student_id' not in session:
		return redirect(url_for('student_login'))

		
	det = db.session.get(Student,id)
	return render_template('student_profile.html',detail=det)



# editing students details
@app.route("/student_profile/<id>/edit", methods=['GET','POST'])
def student_profile_edit(id):

	# if form is submitted with new data 
	if request.method == 'POST':
		# updating only the fields that are filled 
		student = db.session.get(Student,id)
		items = request.form.items()
		for key,value in items:
			if value.strip() != '':
				setattr(student,key,value.strip())
		db.session.commit()

		# return to the profile page 
		return redirect(url_for("student_profile",id=id))
			

	cou = Course.query.all()
	return render_template('student_profile_edit.html',id=id,courses=cou)









# running the app whenever the file is executed 
if __name__ == "__main__":

	# creating all the database files in local storage
	with app.app_context():
		db.create_all()
		# db.drop_all()

		# checking if admin credentials are present if not present then create the new one 
		cred = db.session.get(Admin,"admin")
		if not cred:
			admin = Admin(user_id="admin", password="admin")
			db.session.add(admin)
			db.session.commit()


		# checking for a default 
		examin = db.session.get(Examiner,7000)
		if not examin: 
			db.session.add(Examiner(id=7000,name='examiner', email='demo@exam.com',department='CS', username='examiner', password='demo'))
			db.session.commit()

		# checking for the default student 
		stu = db.session.get(Student,1000)
		if not stu:
			db.session.add(Student(id=1000,course='MAD1',name="Harsh Vardhan",email="demo@gmail.com",number='0000112210',username='demo',password='demo'))
			db.session.commit()

		# checking a default course
		cou = db.session.get(Course,9000)
		if not cou:
			db.session.add(Course(id=9000,code='MAD1',name='Modern App Dev',description='This is for the back end programming'))
			db.session.commit()

		# # checking a default examination
		exa = db.session.get(Examination,3000)
		if not exa:
			db.session.add(Examination(id=3000,course_id=9000,name='End-term',type='Assesment',duration='2hrs',max_mark='100',exam_date=datetime(2026,12,12)))
			db.session.commit()


	#running the application 
	app.run(debug=True)


