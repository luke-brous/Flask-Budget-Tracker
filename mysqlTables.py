import os
from dotenv import load_dotenv
import mysql.connector

load_dotenv()

def main():
    # make a connection to the database server; note we specify which database to use
    connection = mysql.connector.connect(
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        host=os.getenv('DB_HOST'),
        database=os.getenv('DB_NAME')
    )

    cursor = connection.cursor()

    addentry = """
    CREATE TABLE users (
        user_id INT AUTO_INCREMENT PRIMARY KEY,
        age INT NOT NULL,
        employed BOOLEAN,
        first_name VARCHAR(50) NOT NULL,
        last_name VARCHAR(50),
        phone_number VARCHAR(25) NOT NULL,
        username VARCHAR(50), 
        password VARCHAR(255)
    );
    """
    cursor.execute(addentry)

    addentry2 = """
    CREATE TABLE category (
        category_id INT AUTO_INCREMENT PRIMARY KEY,
        category_name VARCHAR(100) NOT NULL,
        category_group VARCHAR(50) DEFAULT 'General'
    );
    """
    cursor.execute(addentry2)

    addentry3 = """
    CREATE TABLE expenses (
        expense_id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT,
        category_id INT,
        amount DECIMAL(10,2) NOT NULL,
        date_of_expense DATE NOT NULL,
        description TEXT,
        FOREIGN KEY (user_id) REFERENCES user(user_id),
        FOREIGN KEY (category_id) REFERENCES category(category_id)
    );
    """
    cursor.execute(addentry3)

    # Create 'budget_plan' table
    addentry4 = """
    CREATE TABLE budget_plan (
        budget_plan_id INT AUTO_INCREMENT PRIMARY KEY,
        budget_plan_name VARCHAR(100) NOT NULL,
        start_date DATE NOT NULL,
        end_date DATE NOT NULL
    );
    """
    cursor.execute(addentry4)

    # Create 'budget_allocation' table
    addentry5 = """
    CREATE TABLE budget_allocation (
        allocation_id INT AUTO_INCREMENT PRIMARY KEY,
        budget_plan_id INT,
        user_id INT,
        category_id INT,
        allocated_amount DECIMAL(15,2) NOT NULL,
        FOREIGN KEY (budget_plan_id) REFERENCES budget_plan(budget_plan_id),
        FOREIGN KEY (user_id) REFERENCES user(user_id),
        FOREIGN KEY (category_id) REFERENCES category(category_id)
    );
    """
    cursor.execute(addentry5)

    # make sure data is committed to the database
    connection.commit()

    # clean up after ourselves
    cursor.close()
    connection.close()

main()
