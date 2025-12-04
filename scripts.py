#script routes flask py
from flask import Flask, render_template, redirect, url_for,flash, session, request
from flask_mysqldb import MySQL
from functools import wraps #creates login decorator helps push client to sign up if not already

from flask_wtf import FlaskForm
from wtforms import StringField,PasswordField, SubmitField, IntegerField
from wtforms.validators import DataRequired, Length
from werkzeug.security import generate_password_hash, check_password_hash

@app.route('/login', methods=['GET', 'POST']) #when styling this, make sure to say to user be extra careful with your user and password 
def login():
    form = LoginForm()
    if form.validate_on_submit():
        username = form.username.data
        password_input = form.password.data

        cur = mysql.connection.cursor()
        cur.execute("SELECT password FROM users WHERE username = %s", (username, ))
        user = cur.fetchone()
        #cur.close() commented out because if your user and pass dont go thru we still need a cursor

        #hashed passwords
        if user:
            # User exists, now check password
            if check_password_hash(user[0], password_input):
                session['username'] = username
                flash('Login successful!', 'success')
                cur.close()
                next_page = session.get('next', url_for('create_budget'))
                session.pop('next', None)
                return redirect(next_page)
            else:
                flash('Invalid password. Please try again.', 'error')
        else:
            flash('Username does not exist. Please register for one')
            return redirect(url_for('register'))
        cur.close()

    return render_template('login.html', form=form)
            
            

#two create budget routes from the client choosing to create account vs already having one and signing in
@app.route('/create-budget', methods=['GET', 'POST'])
@login_required
def create_budget():
    if request.method == 'POST':
       #form submission
        return f"Welcome, {session['username']} to your journey to financial freedom"
    else:
        #get request
        return render_template('create_budget.html', title="Budget")

    # if 'username' in session:
    #     return f"Welcome, {session['username']}!"
    # else:
    #     return redirect(url_for('login')) commented out bc redundant due to the wrapping function


@app.route('/')
@app.route('/home')
def homePage():
    title = "Budget App"
    resources = "Resources"
    create_budget = "Budget"
    summary = "Summary"
    description = "Track your expenses and manage your budget effectively, all in one place."
    return render_template('index.html', title=title, description=description)