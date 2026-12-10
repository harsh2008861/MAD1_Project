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
	rubiks = Exam_Rub.query.all()
	slots = Exam_slot.query.all()
	bookings = Booking.query.all()
	totals = [len(cou),len(stu),len(examiner),len(exams),len(rubiks),len(slots),len(bookings)]

	# getting all the pending examiners
	pending_examiners = []
	for rows in examiner:
		if rows.status == "DEACTIVE":
			pending_examiners.append([rows.id,rows.name,rows.email,rows.status])

	# getting all the pending students
	pending_students = []
	for rows in stu:
		if rows.status == 'DEACTIVE':	
			pending_students.append([rows.id,rows.name,rows.email,rows.status])


	# check if no pending things
	pending = False
	if (len(pending_examiners) == 0) and (len(pending_students) == 0):
		pending = True

	# throwing the bookings
	pending_bookings = []
	for rows in bookings:
		if rows.status == 'Pending':
			pending_bookings.append([rows.id,rows.student_id,rows.slot_id,rows.booking_date,rows.status])

	return render_template("admin_dashboard.html",bookings=pending_bookings,pending=pending,examiners_status=pending_examiners,students_status=pending_students,total=totals)



# logout feature for the admin 
@app.route("/admin_logout")
def admin_logout():
	session.pop("admin_id",None)
	return redirect(url_for("admin_login"))

# activating the examiners
@app.route("/admin/dashboard/act/examiner/<id>", methods=['GET','POST'])
def admin_dashboard_act(id):
	obj = Examiner.query.get(id)
	obj.status = 'ACTIVATE'
	db.session.commit()
	return redirect(url_for('admin_dashboard'))

# deleting the examiners
@app.route("/admin/dashboard/del/examiner/<id>", methods=['GET','POST'])
def admin_dashboard_del(id):
	obj = Examiner.query.get(id)
	db.session.delete(obj)
	db.session.commit()
	return redirect(url_for('admin_dashboard'))

# activating the student
@app.route("/admin/dashboard/act/student/<id>", methods=['GET','POST'])
def admin_dashboard_act_stu(id):
	obj = Student.query.get(id)
	obj.status = 'ACTIVATE'
	db.session.commit()
	return redirect(url_for('admin_dashboard'))

# deleting the students
@app.route("/admin/dashboard/del/student/<id>", methods=['GET','POST'])
def admin_dashboard_del_stu(id):
	obj = Student.query.get(id)
	db.session.delete(obj)
	db.session.commit()
	return redirect(url_for('admin_dashboard'))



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
	# if searched then use the filter else throw the exams object 
	q = request.args.get('search', '').strip()
	if q:
		if q.isdigit():
			exams = Examination.query.filter_by(id=int(q)).all()
		else:
			exams = Examination.query.filter(Examination.name.ilike(f'%{q}%')).all()
	else:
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
		examiner = request.form['examiner']
		sc_start = request.form.get('slot_creation_start')
		sc_end = request.form.get('slot_creation_end')
		sb_start = request.form.get('slot_booking_start')
		sb_end = request.form.get('slot_booking_end')
		slot_creation_start = date.fromisoformat(sc_start) if sc_start else None
		slot_creation_end = date.fromisoformat(sc_end) if sc_end else None
		slot_booking_start = date.fromisoformat(sb_start) if sb_start else None
		slot_booking_end = date.fromisoformat(sb_end) if sb_end else None

		# checking the uniqueness
		name = name.upper()
		duration = str(duration) + 'hrs'
		exam_date = date.fromisoformat(exam_date) if date else None
		fil = Examination.query.filter_by(name=name).first()
		if fil:
			return f'Name `{name}` already exist'
		else:
			db.session.add(Examination(course_id=course_id,name=name,examiner_id=examiner,type=type.upper(),duration=duration,max_mark=max_mark,status=status.title(),slot_creation_start=slot_creation_start,slot_creation_end=slot_creation_end,slot_booking_start=slot_booking_start,slot_booking_end=slot_booking_end,exam_date=exam_date))
			db.session.commit()
			return redirect(url_for('admin_exams_add'))

	# for get method 
	course = Course.query.all()
	examiners = Examiner.query.all()
	return render_template('admin_exams_add.html',course=course,examiners=examiners)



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
		#inserting only the fields that the user typed in the input box 
		# what for date constraints??
		items = request.form.items()
		date_fields = ['exam_date', 'slot_creation_start', 'slot_creation_end', 'slot_booking_start', 'slot_booking_end']
		for key,value in items:
			if value.strip() != "":
				if key in date_fields:
					setattr(exams, key, date.fromisoformat(value.strip()))
				else:
					setattr(exams,key,value.strip())
		db.session.commit()
		return redirect(url_for('admin_exams'))
	
	exam_row = db.session.get(Examination,id)
	examiners = Examiner.query.all()
	return render_template('admin_exams_edit.html',examiners = examiners,id=id,exam=exam_row)

# # toggling the open and close button on the exams
# @app.route("/admin/dashboard/exams/toggle_creation/<id>")
# def admin_exams_toggle_creation(id):
# 	obj = db.session.get(Examination, id)
# 	obj.slot_creation_status = 'Closed' if obj.slot_creation_status == 'Open' else 'Open'
# 	db.session.commit()
# 	return redirect(url_for('admin_exams'))

# @app.route("/admin/dashboard/exams/toggle_booking/<id>")
# def admin_exams_toggle_booking(id):
# 	obj = db.session.get(Examination, id)
# 	obj.status = 'Closed' if obj.status == 'Booking Open' else 'Booking Open'
# 	db.session.commit()
# 	return redirect(url_for('admin_exams'))



# admin student Implementation
@app.route("/admin/dashboard/students", methods=['GET','POST'])
def admin_students():

	q = request.args.get('search', '').strip()
	if q:
		if q.isdigit():
			student = Student.query.filter_by(id=int(q)).all()
		else:
			student = Student.query.filter(Student.name.ilike(f'%{q}%')).all()
	else:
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

	q = request.args.get('search', '').strip()
	if q:
		if q.isdigit():
			examiner = Examiner.query.filter_by(id=int(q)).all()
		else:
			examiner = Examiner.query.filter(Examiner.name.ilike(f'%{q}%')).all()
	else:
		examiner = Examiner.query.all()
	total = len(examiner)
	return render_template('admin_examiners.html',examiner_table=examiner,total=total)
	
# adding the examiners
@app.route("/admin/dashboard/examiners/add" , methods=['GET','POST'])
def admin_examiners_add():

	if request.method == "POST":
		# id = request.form['id']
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
		db.session.add(Examiner(name=name,email=email,department=department,username=username,password=password,status=status))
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




# Exam Rubriks
@app.route("/admin/dashboard/exam_rub", methods=['get','POST'])
def admin_exam_rub():

	
	details = Exam_Rub.query.all()
	total = len(details)
	return render_template('admin_exam_rub.html',details=details,total=total)



# addin the rubrk
@app.route("/admin/dashboard/exam_rub/add" , methods=['GET','POST'])
def admin_rubrik_add():

	if request.method == "POST":
		exam_id = request.form['exam_id']
		cri_name = request.form['cri_name']
		max_mark = request.form['max_mark']
		weitage = request.form['weitage']
		description = request.form['description']

		obj = Exam_Rub(exam_id=exam_id,cri_name=cri_name,max_mark=max_mark,weitage=weitage,description=description)
		db.session.add(obj)
		db.session.commit()
		return redirect(url_for('admin_exam_rub'))

	
	exams = Examination.query.all()
	return render_template('admin_rubrik_add.html',exams=exams)


# exam rubriks delete
@app.route("/admin/dashboard/exam_rub/del/<id>", methods=['GET','POST'])
def admin_rubriks_delete(id):
	obj = Exam_Rub.query.get(id)
	db.session.delete(obj)
	db.session.commit()
	return redirect(url_for('admin_exam_rub'))



# exam slot booking
@app.route("/admin/dashboard/slot", methods=['GET','POST']) 
def admin_slots():

	data = Exam_slot.query.all()
	total = len(data)
	return render_template('admin_slot.html',data=data,total=total)


# exam slots addition 
@app.route("/admin/dashboard/slot/add", methods=['GET','POST'])
def admin_slots_add():
	if request.method == 'POST':
		
		exam_id = request.form["exam_id"]
		examiner_id = request.form['examiner_id']
		start_time = request.form['start_time']
		end_time = request.form['end_time']
		available_seat =request.form['available_seat']
		status = request.form['status']
		exam_date = request.form['exam_date']

		# converting date
		exam_date = date.fromisoformat(exam_date)
		start_time = time.fromisoformat(start_time)
		end_time = time.fromisoformat(end_time)
		
		
		obj = Exam_slot(exam_id=exam_id,examiner_id=examiner_id,start_time=start_time,end_time=end_time,exam_date=exam_date,available_seat=available_seat,status=status)
		db.session.add(obj)
		db.session.commit()
		return redirect(url_for('admin_slots'))

	
	exams = Examination.query.all()
	examiners =Examiner.query.all()
	return render_template('admin_slot_add.html',examiners=examiners,exams=exams)




# deleting the slot 
@app.route("/admin/dashboard/slot/del/<id>", methods=['GET','POST'])
def admin_slots_delete(id):
	obj = Exam_slot.query.get(id)
	db.session.delete(obj)
	db.session.commit()
	return redirect(url_for('admin_slots'))

#editing slot
@app.route("/admin/dashboard/slot/edit/<id>", methods=['GET', 'POST'])
def admin_slots_edit(id):
    slot = db.session.get(Exam_slot, id)
    if request.method == 'POST':
        for key, value in request.form.items():
            if value.strip() != "":
                if key == 'exam_date':
                    setattr(slot, key, date.fromisoformat(value.strip()))
                elif key in ['start_time', 'end_time']:
                    setattr(slot, key, time.fromisoformat(value.strip()))
                else:
                    setattr(slot, key, value.strip())
        db.session.commit()
        return redirect(url_for('admin_slots'))

    examiners = Examiner.query.all()
    return render_template('admin_slot_edit.html', id=id, slot=slot, examiners=examiners)

















# Booking Summary (❁´◡`❁)
@app.route("/admin/dashboard/booking")
def admin_bookings():
	# search query 
	q = request.args.get('search', '').strip()
	if q:
		if q.isdigit():
			data = Booking.query.filter_by(id=int(q)).all()
		else:
			data = Booking.query.join(Student).filter(Student.name.ilike(f'%{q}%')).all()
	else:
		data = Booking.query.all()
	total = len(data)
	return render_template('admin_bookings.html',data=data,total=total)

#adding the new entry in booking list 
@app.route("/admin/dashboard/booking/add",methods=['GET','POST'])
def admin_bookings_add():
	if request.method == 'POST':
		student_id = request.form['student_id']
		slot_id = request.form['slot_id']
		booking_date = request.form["booking_date"]
		status = request.form['status']
		# formatting the dating and creting the object
		booking_date = date.fromisoformat(booking_date)
		new_obj = Booking(student_id=student_id,slot_id=slot_id,booking_date=booking_date,status=status)
		db.session.add(new_obj)
		db.session.commit()
		return redirect(url_for('admin_bookings'))

	students = Student.query.all()
	slots = Exam_slot.query.all()
	return render_template('admin_book_new.html',students=students,slots=slots)


# deleting the bookings
@app.route("/admin/dashboard/booking/delete/<id>", methods=['GET','POST'])
def admin_bookings_delete(id):
	obj = Booking.query.get(id)
	db.session.delete(obj)
	db.session.commit()
	return redirect(url_for('admin_bookings'))

# status update of booking
@app.route("/admin/dashboard/bookings/update/<id>",methods=['GET','POST'])
def admin_bookings_edi(id):
	obj = Booking.query.get(id)
	obj.status = 'Booked'
	db.session.commit()
	return redirect(url_for('admin_dashboard'))


# changing the booking schedule 
@app.route("/admin/dashboard/booking/reschedule/<id>", methods=['GET', 'POST'])
def admin_bookings_reschedule(id):
    booking = db.session.get(Booking, id)
    if request.method == 'POST':
        if request.form.get('slot_id'):
            booking.slot_id = int(request.form['slot_id'])
        if request.form.get('booking_date'):
            booking.booking_date = date.fromisoformat(request.form['booking_date'])
        if request.form.get('status'):
            booking.status = request.form['status']
        db.session.commit()
        return redirect(url_for('admin_bookings'))

    slots = Exam_slot.query.all()
    return render_template('admin_booking_edit.html', id=id, booking=booking, slots=slots)













# Examiner Section 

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

		# checking if user or email not currently exist
		if Examiner.query.filter_by(email=email).first() or Examiner.query.filter_by(username=user_name).first():
			return 'Already exist'
	
	# adding the data
		new_examin = Examiner(name=name,email=email,department=department,username=user_name,password=pass_key)
		db.session.add(new_examin)
		db.session.commit()
	#returning to the login page after registration done 
		return redirect(url_for('examiner_login'))

	# fot http get method set the register form page 
	return render_template('examiner_register_form.html')

# examiner login 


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
				return redirect(url_for('examiner_dashboard' , username=i.name,id=i.id))

	# for the get method return thid 
	return render_template('examiner_login.html')


# logout the examiner
@app.route("/examiner/logout")
def examiner_logout():
	session.pop('examiner_id',None)
	return redirect(url_for('examiner_login'))



@app.route('/examiner/dashboard/<int:id>/<username>')
def examiner_dashboard(id,username):
	# checking the presence of the session key
	if 'examiner_id' not in session:
		return redirect(url_for('examiner_login'))

	# checking if the examiner is not approved 
	obj = Examiner.query.get(id)
	if obj.status != 'ACTIVATE':
		return redirect(url_for('examiner_logout'))

	examin = Examination.query.filter_by(examiner_id=id).all()
	return render_template('examiner_dashboard.html',exams=examin,username=username,id=id)




# closing the bookings status
@app.route("/examiner/dashboard/clo/<username>/<id>")
def examiner_booking_close(id,username):
	if 'examiner_id' not in session:
		return redirect(url_for('examiner_login'))

	ob = db.session.get(Examination, id)
	ob.status = 'CLOSED'
	db.session.commit()

	return redirect(url_for('examiner_dashboard',id=session['examiner_id'],username=username))




# Activating the bookings status
@app.route("/examiner/dashboard/open/<username>/<id>")
def examiner_booking_open(id,username):
	if 'examiner_id' not in session:
		return redirect(url_for('examiner_login'))

	ob = db.session.get(Examination, id)
	ob.status = 'Booking Open'
	db.session.commit()
	return redirect(url_for('examiner_dashboard',id=session['examiner_id'],username=username))


# View slots for an assigned exam
@app.route("/examiner/slots/<int:exam_id>")
def examiner_slots(exam_id):
	if 'examiner_id' not in session:
		return redirect(url_for('examiner_login'))
	examiner = db.session.get(Examiner, session['examiner_id'])
	exam = db.session.get(Examination, exam_id)
	slots = Exam_slot.query.filter_by(exam_id=exam_id, examiner_id=examiner.id).all()
	return render_template('examiner_slots.html', slots=slots, exam=exam, examiner=examiner)


# Create slot (only during slot creation period)
@app.route("/examiner/slots/<int:exam_id>/add", methods=['GET', 'POST'])
def examiner_slot_add(exam_id):
	if 'examiner_id' not in session:
		return redirect(url_for('examiner_login'))
	exam = db.session.get(Examination, exam_id)
	today = date.today()

	if exam.status != 'Slot Creation':
		return "Slot creation is currently closed for this exam"
	if exam.slot_creation_start and exam.slot_creation_end:
		if not (exam.slot_creation_start <= today <= exam.slot_creation_end):
			return "Current date is outside the slot creation period"

	if request.method == 'POST':
		exam_date = date.fromisoformat(request.form['exam_date'])
		start_time = time.fromisoformat(request.form['start_time'])
		end_time = time.fromisoformat(request.form['end_time'])
		max_capacity = int(request.form['max_capacity'])

		new_slot = Exam_slot(
			exam_id=exam_id,
			examiner_id=session['examiner_id'],
			exam_date=exam_date,
			start_time=start_time,
			end_time=end_time,
			max_capacity=max_capacity,
			available_seat=max_capacity,
			status='Available'
		)
		db.session.add(new_slot)
		db.session.commit()
		return redirect(url_for('examiner_slots', exam_id=exam_id))

	return render_template('examiner_slot_add.html', exam=exam)


# Update slot (only before booking starts)
@app.route("/examiner/slots/edit/<int:slot_id>", methods=['GET', 'POST'])
def examiner_slot_edit(slot_id):
	if 'examiner_id' not in session:
		return redirect(url_for('examiner_login'))
	slot = db.session.get(Exam_slot, slot_id)
	exam = db.session.get(Examination, slot.exam_id)

	if exam.status == 'Booking Open' or (exam.slot_booking_start and date.today() >= exam.slot_booking_start):
		return "Cannot update slot after booking has started"

	if request.method == 'POST':
		for key, value in request.form.items():
			if value.strip() != "":
				if key == 'exam_date':
					setattr(slot, key, date.fromisoformat(value.strip()))
				elif key in ['start_time', 'end_time']:
					setattr(slot, key, time.fromisoformat(value.strip()))
				elif key == 'max_capacity':
					slot.max_capacity = int(value.strip())
					slot.available_seat = int(value.strip())
				else:
					setattr(slot, key, value.strip())
		db.session.commit()
		return redirect(url_for('examiner_slots', exam_id=slot.exam_id))

	return render_template('examiner_slot_edit.html', slot=slot, exam=exam)


# Delete slot (only before booking starts)
@app.route("/examiner/slots/del/<int:slot_id>")
def examiner_slot_del(slot_id):
	if 'examiner_id' not in session:
		return redirect(url_for('examiner_login'))
	slot = db.session.get(Exam_slot, slot_id)
	exam = db.session.get(Examination, slot.exam_id)

	if exam.status == 'Booking Open' or (exam.slot_booking_start and date.today() >= exam.slot_booking_start):
		return "Cannot remove slot after booking has started"

	exam_id = slot.exam_id
	db.session.delete(slot)
	db.session.commit()
	return redirect(url_for('examiner_slots', exam_id=exam_id))


# View students booked for a slot
@app.route("/examiner/slots/<int:slot_id>/bookings")
def examiner_slot_bookings(slot_id):
	if 'examiner_id' not in session:
		return redirect(url_for('examiner_login'))
	
	examiner = db.session.get(Examiner, session['examiner_id'])
	slot = db.session.get(Exam_slot, slot_id)
	exam = db.session.get(Examination, slot.exam_id)
	bookings = Booking.query.filter_by(slot_id=slot_id).all()

	booked_list = []
	for b in bookings:
		stu = db.session.get(Student, b.student_id)
		booked_list.append((b, stu))

	return render_template('examiner_slot_bookings.html', slot=slot, exam=exam, booked_list=booked_list,examiner=examiner)


# Evaluate student using examination rubrics
@app.route("/examiner/evaluate/<int:booking_id>", methods=['GET', 'POST'])
def examiner_evaluate(booking_id):
	if 'examiner_id' not in session:
		return redirect(url_for('examiner_login'))

	booking = Booking.query.get(booking_id)
	slot = Exam_slot.query.get(booking.slot_id)
	exam = Examination.query.get(slot.exam_id)
	student = Student.query.get(booking.student_id)
	rubrics = Exam_Rub.query.filter_by(exam_id=exam.id).all()

	if request.method == 'POST':
		marks_list = request.form.getlist('marks')
		total = 0
		for m in marks_list:
			total = total + int(m)

		booking.marks = total
		booking.remarks = request.form['remarks']
		booking.status = 'Completed'
		db.session.commit()
		return redirect(url_for('examiner_slot_bookings', slot_id=slot.id))

	return render_template('examiner_evaluate.html', booking=booking, slot=slot, exam=exam, student=student, rubrics=rubrics)
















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

		# check if passwords already exist
		if Student.query.filter_by(email=email).first() or Student.query.filter_by(username=username).first() or Student.query.filter_by(number=number).first():
			return 'Student already exists'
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
	session.pop('student_id',None)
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
	if 'student_id' not in session:
		return redirect(url_for("student_login"))

	exam = Examination.query.all()
	q = request.args.get('search', '').strip()
	status_filter = request.args.get('status', '').strip()
# searching using input search 
	if q:
		if q.isdigit():
			exam = Examination.query.filter_by(id=int(q)).all()
		else:
			exam = Examination.query.filter(Examination.name.ilike(f'%{q}%')).all()
	elif status_filter:
		exam = Examination.query.filter_by(status=status_filter).all()

	return render_template("student_dashboard_exam.html",exams=exam,name=username,username=username,id=id)



# View available slots for an exam
@app.route('/students/dashboard/<username>/<id>/exams/<int:exam_id>/slots')
def student_exam_slots(username, id, exam_id):
	if 'student_id' not in session:
		return redirect(url_for("student_login"))

	exam = db.session.get(Examination, exam_id)
	slots = Exam_slot.query.filter_by(exam_id=exam_id).all()
	return render_template('student_exam_slots.html', slots=slots, exam=exam, username=username, id=id)


# Book an available slot
@app.route('/students/dashboard/<username>/<id>/book/<int:slot_id>')
def student_book_slot(username, id, slot_id):
	if 'student_id' not in session:
		return redirect(url_for("student_login"))

	slot = db.session.get(Exam_slot, slot_id)
	exam = db.session.get(Examination, slot.exam_id)
	today = date.today()

	if exam.status != 'Booking Open':
		return "Booking is closed for this examination"
	if exam.slot_booking_start and exam.slot_booking_end:
		if not (exam.slot_booking_start <= today <= exam.slot_booking_end):
			return "Current date is outside the slot booking window"
	if slot.available_seat <= 0:
		return "No seats available in this slot"

	# Prevent booking multiple active slots for the same exam
	exam_slot_ids = [s.id for s in Exam_slot.query.filter_by(exam_id=exam.id).all()]
	existing = Booking.query.filter(
		Booking.student_id == int(id),
		Booking.slot_id.in_(exam_slot_ids),
		Booking.status == 'Booked').first()
	if existing:
		return "You already have an active booking for this exam"

	new_booking = Booking(student_id=int(id), slot_id=slot_id, booking_date=today, status='Booked')
	slot.available_seat -= 1
	if slot.available_seat == 0:
		slot.status = 'Full'
	db.session.add(new_booking)
	db.session.commit()
	return redirect(url_for('student_bookings', username=username, id=id))


# View booking status, examination history, and published results/remarks
@app.route('/students/dashboard/<username>/<id>/bookings')
def student_bookings(username, id):
	if 'student_id' not in session:
		return redirect(url_for("student_login"))

	all_bookings = Booking.query.filter_by(student_id=int(id)).all()
	active_list = []
	history_list = []

	for b in all_bookings:
		slot = db.session.get(Exam_slot, b.slot_id)
		exam = db.session.get(Examination, slot.exam_id) if slot else None
		if b.status == 'Booked' or b.status == 'Pending':
			active_list.append((b, slot, exam))
		else:
			history_list.append((b, slot, exam))

	return render_template('student_bookings.html', active_list=active_list, history_list=history_list, username=username, id=id)


# Cancel booking before the booking deadline
@app.route('/students/dashboard/<username>/<id>/cancel/<int:booking_id>')
def student_cancel_booking(username, id, booking_id):
	if 'student_id' not in session:
		return redirect(url_for("student_login"))

	booking = db.session.get(Booking, booking_id)
	slot = db.session.get(Exam_slot, booking.slot_id)
	exam = db.session.get(Examination, slot.exam_id)

	if exam.slot_booking_end and date.today() > exam.slot_booking_end:
		return "Booking deadline has passed; cancellation is no longer allowed"

	booking.status = 'Cancelled'
	slot.available_seat += 1
	slot.status = 'Available'
	db.session.commit()
	return redirect(url_for('student_bookings', username=username, id=id))







# upcoming exam view tab open the rubriks
@app.route('/students/dashboard/<username>/<id>/<int:exam_id>')
def student_dashboard_rubrik(id,username,exam_id):

	# getting all the informations from the rubrik
	det = Exam_Rub.query.filter(Exam_Rub.exam_id == exam_id).all()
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


