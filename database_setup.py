import mysql.connector
from db_config import DB_CONFIG

def setup_database():
    try:
        db = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        cursor = db.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        print(f"Database '{DB_CONFIG['database']}' created or already exists.")
        cursor.execute(f"USE {DB_CONFIG['database']}")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS recipients (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255),
                street VARCHAR(255),
                house_number VARCHAR(50),
                postal_code VARCHAR(20),
                city VARCHAR(100)
            )
        """)
        print("Table 'recipients' created or already exists.")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS parcels (
                id INT AUTO_INCREMENT PRIMARY KEY,
                weight FLOAT,
                value DECIMAL(10, 2),
                recipient_id INT,
                FOREIGN KEY (recipient_id) REFERENCES recipients(id)
            )
        """)
        print("Table 'parcels' created or already exists.")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS departments (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) UNIQUE,
                rule VARCHAR(255)
            )
        """)
        print("Table 'departments' created or already exists.")
        # Insert default departments if not present
        default_departments = [
            ("Mail", "weight <= 1"),
            ("Regular", "weight > 1 and weight <= 10"),
            ("Heavy", "weight > 10"),
            ("Insurance", "value > 1000")
        ]
        for name, rule in default_departments:
            cursor.execute("SELECT COUNT(*) FROM departments WHERE name=%s", (name,))
            if cursor.fetchone()[0] == 0:
                cursor.execute("INSERT INTO departments (name, rule) VALUES (%s, %s)", (name, rule))
        db.commit()
    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        if 'db' in locals() and db.is_connected():
            cursor.close()
            db.close()
            print("MySQL connection is closed.")

if __name__ == "__main__":
    setup_database() 