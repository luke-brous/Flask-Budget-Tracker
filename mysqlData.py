import os
from dotenv import load_dotenv
import mysql.connector


load_dotenv()

def main():
    # Establish connection to the MySQL database
    connection = mysql.connector.connect(
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        host=os.getenv('DB_HOST'),
        database=os.getenv('DB_NAME')
    )
    cursor = connection.cursor()

    try:
        # Insert users first
        print("Inserting users...")
        add_users = """
        INSERT INTO users (age, employed, first_name, last_name, phone_number) VALUES
        (22, TRUE, 'Jane', 'Doe', '203-555-1020'),
        (39, FALSE, 'John', 'Brown', '802-555-3344'),
        (60, TRUE, 'Luke', 'Robert', '731-555-7788');
        """
        cursor.execute(add_users)
        connection.commit()
        print("Users inserted successfully.")

        # Insert categories
        print("Inserting categories...")
        add_categories = """
        INSERT INTO category (category_name, category_group) VALUES
        ('Food', 'Essential'),
        ('Transportation', 'Essential'),
        ('Education', 'Investment'),
        ('Shopping', 'Discretionary'),
        ('Entertainment', 'Discretionary'),
        ('Healthcare', 'Essential');
        """
        cursor.execute(add_categories)
        connection.commit()
        print("Categories inserted successfully.")

        # Insert budget plans
        print("Inserting budget plans...")
        add_budget_plans = """
        INSERT INTO budget_plan (budget_plan_name, start_date, end_date) VALUES
        ('April 2025 Spending', '2025-04-01', '2025-04-30'),
        ('#1 Budget', '2025-05-01', '2025-05-31');
        """
        cursor.execute(add_budget_plans)
        connection.commit()
        print("Budget plans inserted successfully.")

        # Insert expenses AFTER users and categories
        print("Inserting expenses...")
        add_expenses = """
        INSERT INTO expenses (user_id, category_id, amount, date_of_expense, description) VALUES
        (1, 1, 52.75, '2025-04-03', 'Groceries'),
        (1, 2, 9.50, '2025-04-04', 'Bus ticket'),
        (2, 4, 120.00, '2025-04-06', 'Clothing purchase');
        """
        cursor.execute(add_expenses)
        connection.commit()
        print("Expenses inserted successfully.")

        # Insert budget allocations
        print("Inserting budget allocations...")
        add_allocations = """
        insert into budget_allocation (budget_plan_id, user_id, category_id, allocated_amount) VALUES
        (1, 1, 1, 300.00),
        (1, 1, 2, 100.00), 
        (1, 1, 3, 80.00),  
        (1, 2, 1, 250.00), 
        (1, 2, 4, 150.00), 
        (1, 2, 5, 100.00), 
        (2, 3, 1, 275.00), 
        (2, 3, 2, 90.00),  
        (2, 3, 6, 120.00), 
        (2, 3, 3, 110.00); 
        """
        cursor.execute(add_allocations)
        connection.commit()
        print("Budget allocations inserted successfully.")

    except mysql.connector.Error as err:
        print(f"Error: {err}")
        connection.rollback()

    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    main()
