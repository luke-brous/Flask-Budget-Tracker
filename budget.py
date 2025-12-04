import os
from dotenv import load_dotenv # Import this to read the .env file
from flask import Flask, render_template, redirect, url_for,flash, session, request
from flask_mysqldb import MySQL
from functools import wraps #creates login decorator helps push client to sign up if not already
import MySQLdb.cursors
from flask_wtf import FlaskForm
from wtforms import StringField,PasswordField, SubmitField, IntegerField, BooleanField
from wtforms.validators import DataRequired, Length
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import timedelta

load_dotenv()  # Load environment variables from .env file

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY')  # Use the secret key from environment variable

app.permanent_session_lifetime = timedelta(minutes=30)

app.config['MYSQL_HOST'] = os.getenv('DB_HOST')
app.config['MYSQL_USER'] = os.getenv('DB_USER')
app.config['MYSQL_PASSWORD'] = os.getenv('DB_PASSWORD')
app.config['MYSQL_DB'] = os.getenv('DB_NAME')


mysql = MySQL(app)


external_links = {
    "RocketMoney":"https://www.rocketmoney.com/",
    "SNAP":"https://www.tn.gov/humanservices/for-families/supplemental-nutrition-assistance-program-snap.html",
    "FinanceForEveryone" : "https://www.edx.org/learn/financial-literacy/the-university-of-michigan-finance-for-everyone-smart-tools-for-decision-making?utm_source=website&utm_medium=partner-marketing&utm_campaign=michiganx&utm_term=Finance+for+Everyone%3A+Smart+Tools+for+Decision-Making&utm_content=michigan-online"
}

#login_required wrapping function 
def login_required(f):
    @wraps(f)
    def decorated_func(*args,**kwargs):
        if 'username' not in session:
            session['next'] = request.url
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_func

#dropdown form




#login form
class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(1,50)])
    password = PasswordField('Password', validators=[DataRequired(), Length(1, 100)])
    submit = SubmitField('Login')

#register form
class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(1,50)])
    password = PasswordField('Password', validators=[DataRequired(), Length(1, 100)])
    age = IntegerField('Age', validators=[DataRequired()])
    employed = BooleanField('Employed')
    first_name = StringField('First Name', validators=[DataRequired(),Length(1,50)])
    last_name = StringField('Last Name', validators=[Length(1,50)])
    phone_num = StringField('Phone Number(with dashes)', validators=[DataRequired(),Length(1,50)])
    submit = SubmitField('Register')



#new user register
@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        username = form.username.data
        password_input = form.password.data
        age = form.age.data
        employed = form.employed.data
        first_name= form.first_name.data
        last_name=form.last_name.data
        phone_num = form.phone_num.data
        
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cur.execute("SELECT * FROM users WHERE username = %s", (username,))
        existing_user = cur.fetchone()
        if existing_user:
            flash('Username already exists. Please choose a different one.', 'danger')
            cur.close()
            return redirect(url_for('register'))
        
        
        

        hashed_password = generate_password_hash(password_input)

        cur = mysql.connection.cursor()
        cur.execute(""" INSERT INTO users(username,password,age,employed,first_name,last_name,phone_number)
                    VALUES (%s, %s, %s,%s, %s, %s, %s)""", (username, hashed_password, age, employed,first_name, last_name, phone_num))

        mysql.connection.commit()
        cur.close()
        
        return redirect(url_for('homePage'))
    return render_template('register.html', form=form)

#login page
@app.route('/login', methods=['GET', 'POST']) # r when styling this, make sure to say to user be extra careful with your user and password 
def login():
    form = LoginForm()
    if form.validate_on_submit():
        username = form.username.data
        password_input = form.password.data

        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cur.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cur.fetchone()



        #hashed passwords
        if user:
            # User exists, now check password
            if check_password_hash(user['password'], password_input):
                session.permanent = True
                session['username'] = user['username']
                session['user_id'] = user['user_id'] 
                session['first_name'] = user['first_name']
                flash('Login successful!', 'success')
                cur.close()
                next_page = session.get('next', url_for('create_budget'))
                session.pop('next', None)
                return redirect(next_page)
            else:
                flash('Invalid password. Please try again.', 'danger')
                cur.close()
                return redirect(url_for('login'))
        else:
            cur.close()
            return redirect(url_for('register'))
        

    return render_template('login.html', form=form)

#logout
@app.route('/logout')
def logout():
    if 'username' in session:
        session.clear()
        return redirect(url_for('homePage'))
    else:
        return redirect(url_for('login'))
    
            
#create budget page

@app.route('/create-budget', methods=['GET', 'POST'])
@login_required
def create_budget():
    user_id = session['user_id']
    first_name = session.get('first_name')
    if request.method == 'POST':
        selected_budget_id = request.form.get('budget_id')
        if selected_budget_id:
            session['selected_budget_id'] = selected_budget_id  # Store in session
    else:
        selected_budget_id = session.get('selected_budget_id') 
    
    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

    # Get all budgets for the user
    cur.execute("SELECT * FROM budget_plan WHERE user_id = %s", (user_id,))
    budget_plan = cur.fetchall()

    # Initialize category_usage as empty dict if no budget selected
    category_usage = {}
    allocations = {}
    expenses = {}

    if selected_budget_id:
        # Get allocations for selected budget
        cur.execute("""
            select categories.category_name, budget_allocation.allocated_amount 
            from budget_allocation 
            join categories ON budget_allocation.category_id = categories.category_id
            where budget_allocation.budget_plan_id = %s and budget_allocation.user_id = %s
        """, (selected_budget_id, user_id))
        query_results = cur.fetchall()

        for row in query_results:
            category_name = row['category_name']
            allocated_amount = row['allocated_amount']
            allocations[category_name] = allocated_amount

        # Get expenses for selected budget
        cur.execute("""
            select categories.category_name, sum(expenses.amount) as total_spent
            from expenses
            join categories on expenses.category_id = categories.category_id
            where expenses.budget_plan_id = %s and expenses.user_id = %s
            group by categories.category_name
        """, (selected_budget_id, user_id))
        expense_records = cur.fetchall()

        for expense_record in expense_records:
            category = expense_record['category_name']
            amount_spent = expense_record['total_spent']
            expenses[category] = amount_spent
            
        # Calculate percentage spent for each category
        category_usage = {}
        for category, allocated in allocations.items():
            spent = expenses.get(category, 0)
            if allocated > 0:
                percent = (spent / allocated) * 100
                category_usage[category] = round(percent, 2)

    # Get all categories for reference
    cur.execute("SELECT * FROM categories")
    categories = cur.fetchall()

    cur.close()

    return render_template('create_budget.html',
                         name=first_name,
                         selected_budget_id=selected_budget_id,
                         budget_plan=budget_plan,
                         categories=categories, 


                         category_usage=category_usage,
                         allocations=allocations,
                         expenses=expenses,
                         _anchor='budget-section',)
#delete budget
@app.route('/delete', methods=['POST'])
def remove_budget():
    user_id = session['user_id']
    budget_name = request.form.get('budget_name')
    cur = mysql.connection.cursor() 

    if not budget_name or budget_name is None:
        return redirect(url_for('create_budget'), _anchor='budget-section')
    

    # Only delete the budget that belongs to the logged-in user
    cur.execute("delete from budget_plan WHERE budget_plan_name = %s AND user_id = %s", (budget_name, user_id))
    mysql.connection.commit()
    cur.close()

    return redirect(url_for('create_budget'))

#create budget
@app.route('/create', methods=['POST'])
def create():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    budget_name = request.form.get('budget_name')
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')

    cur = mysql.connection.cursor()

    if not budget_name or budget_name is None:
        return redirect(url_for('create_budget'))

    # Insert the new budget plan into the database
    cur.execute("INSERT INTO budget_plan (budget_plan_name, start_date, end_date, user_id) VALUES (%s, %s, %s, %s)",
                (budget_name, start_date, end_date, user_id))
    mysql.connection.commit()
    cur.close()

    return redirect(url_for('create_budget'))


@app.route('/add-category', methods=['POST'])
def add_category():
    if 'selected_budget_id' not in session:
        return redirect(url_for('create_budget'))
    
    category_name = request.form['category_name']
    allocation = request.form['allocation']
    user_id = session['user_id']
    selected_budget_id = session.get('selected_budget_id')

    if not selected_budget_id:
        return redirect(url_for('create_budget') + '#budget-section')

    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

    # Check if the category exists
    cur.execute("SELECT category_id FROM categories WHERE category_name = %s", (category_name,))
    category = cur.fetchone()

    if category:
        category_id = category['category_id']

        # Insert allocation only if category exists
        cur.execute("""
            INSERT INTO budget_allocation (budget_plan_id, user_id, category_id, allocated_amount)
            VALUES (%s, %s, %s, %s)
        """, (selected_budget_id, user_id, category_id, allocation))
        
        mysql.connection.commit()
    else:

        cur.close()
    return redirect(url_for('create_budget') + '#category-section')


@app.route('/delete-category', methods=['POST'])
def delete_category():
    if 'selected_budget_id' not in session:
        return redirect(url_for('create_budget') + '#budget-section')
    
    if request.method == 'POST':
        category_id = request.form['category_id']
        user_id = session['user_id']
        
        cur = mysql.connection.cursor()
        # Delete from budget allocations first
        cur.execute("DELETE FROM budget_allocation WHERE category_id = %s AND user_id = %s", (category_id, user_id))
        # Then delete from expenses
        cur.execute("DELETE FROM expenses WHERE category_id = %s AND user_id = %s", (category_id, user_id))
        # Finally delete from categories (if not used by other users)
        
        mysql.connection.commit()
        cur.close()
    return redirect(url_for('create_budget') + '#category-section')

@app.route('/add-expense', methods=['POST'])
def add_expense():
    if 'selected_budget_id' not in session:
        return redirect(url_for('create_budget') + '#budget-section')
    
    if request.method == 'POST':
        category_id = request.form['category_id']
        amount = request.form['amount']
        expense_date = request.form['expense_date']
        description = request.form.get('description', '')
        user_id = session['user_id']
        selected_budget_id = session.get('selected_budget_id')
        
        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO expenses (user_id, category_id, amount, date_of_expense, description, budget_plan_id)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (user_id, category_id, amount, expense_date, description, selected_budget_id))
        
        mysql.connection.commit()
        cur.close()
    return redirect(url_for('create_budget') + '#category-section')



#resource page
@app.route("/resources")
def resources():
    return render_template("resources.html", links=external_links)
#summary page
@app.route('/summary', methods= ['GET','POST'])
@login_required
def summary():
    user_id = session.get('user_id')
    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    
    

    cur.execute("SELECT budget_plan_id, budget_plan_name FROM budget_plan WHERE user_id = %s",(user_id,))
    budget_plan = cur.fetchall()


    selected_budget_id = session.get('selected_budget_id')
    
    total_money_spent = {}
    cat_spending = {}
    by_date_spend = {}


    if request.method == 'POST':
        selected_budget_id = request.form['budget_plan_id']
        session['selected_budget_id'] = selected_budget_id 
        

   
    if selected_budget_id:

    
        cur.execute("""SELECT expenses.user_id,budget_plan.budget_plan_name,SUM(expenses.amount) AS total_spent FROM expenses JOIN budget_plan ON expenses.budget_plan_id = budget_plan.budget_plan_id
        where expenses.user_id = %s and expenses.budget_plan_id =%s GROUP BY expenses.user_id, budget_plan.budget_plan_name""", (user_id,selected_budget_id))   

        total_spent = cur.fetchall()
        
        for row in total_spent: 
            budget_name = row['budget_plan_name']
            tot_spent = row['total_spent']
            total_money_spent[budget_name] = tot_spent

        cur.execute("""SELECT expenses.category_id, categories.category_name,budget_plan.budget_plan_name, sum(expenses.amount) as total_spent
                    from expenses join budget_plan on expenses.budget_plan_id = budget_plan.budget_plan_id join categories on expenses.category_id = categories.category_id
                    where expenses.user_id = %s and expenses.budget_plan_id = %s group by expenses.category_id, categories.category_name,budget_plan.budget_plan_name""",(user_id, selected_budget_id))
        total_spent_per_cat = cur.fetchall()
        
        
        for row in total_spent_per_cat:
            category_id = row['category_id']
            category_name = row['category_name']
            budget_name = row['budget_plan_name']
            total_spent = row['total_spent']

            key = (category_id, category_name, budget_name)
            cat_spending[key] = total_spent

            
            # budget_plan=budget_plan, selected_budget_id=selected_budget_id, category_name=category_name
        
        
        cur.execute("""Select date_of_expense, sum(amount) as total_spent_per_day from expenses
                    where expenses.user_id = %s and expenses.budget_plan_id = %s group by date_of_expense order by total_spent_per_day desc limit 5""",(user_id, selected_budget_id))
        
        by_day_spent = cur.fetchall()
        for row in by_day_spent:
            date = row['date_of_expense']
            amount = row['total_spent_per_day']
            by_date_spend[date] = amount
        
        cur.close()

    
    
  
    return render_template("summary.html", budget_plan=budget_plan, 
                           selected_budget_id=selected_budget_id,
                           total_money_spent=total_money_spent,
                           cat_spending=cat_spending,
                           by_date_spend_dict=by_date_spend)




@app.route('/')
@app.route('/home')
def homePage():
    title = "Budget App"
    description = "Track your expenses and manage your budget effectively, all in one place."
    return render_template('index.html', title=title, description=description)





if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5050)

