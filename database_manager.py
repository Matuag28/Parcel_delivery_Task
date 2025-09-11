import mysql.connector
from db_config import DB_CONFIG

class DatabaseManager:
    def __init__(self):
        self.db_config = DB_CONFIG
        self.connection = None
        self.cursor = None

    def __enter__(self):
        self.connection = mysql.connector.connect(**self.db_config)
        self.cursor = self.connection.cursor()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.connection.is_connected():
            self.connection.commit()
            self.cursor.close()
            self.connection.close()

    def save_recipient_and_get_id(self, recipient):
        sql = "INSERT INTO recipients (name, street, house_number, postal_code, city) VALUES (%s, %s, %s, %s, %s)"
        val = (recipient.name, recipient.address.street, recipient.address.house_number, recipient.address.postal_code, recipient.address.city)
        self.cursor.execute(sql, val)
        return self.cursor.lastrowid

    def save_parcel(self, parcel, recipient_id):
        sql = "INSERT INTO parcels (weight, value, recipient_id) VALUES (%s, %s, %s)"
        val = (parcel.weight, parcel.value, recipient_id)
        self.cursor.execute(sql, val)

    def get_departments(self):
        self.cursor.execute("SELECT id, name, rule FROM departments")
        return self.cursor.fetchall()

    def add_department(self, name, rule):
        sql = "INSERT INTO departments (name, rule) VALUES (%s, %s)"
        self.cursor.execute(sql, (name, rule))

    def update_department(self, dept_id, name, rule):
        sql = "UPDATE departments SET name=%s, rule=%s WHERE id=%s"
        self.cursor.execute(sql, (name, rule, dept_id))

    def delete_department(self, dept_id):
        sql = "DELETE FROM departments WHERE id=%s"
        self.cursor.execute(sql, (dept_id,))

    def get_all_parcels_with_recipient(self):
        self.cursor.execute('''
            SELECT parcels.id, parcels.weight, parcels.value, recipients.name, recipients.street, recipients.house_number, recipients.postal_code, recipients.city
            FROM parcels
            JOIN recipients ON parcels.recipient_id = recipients.id
        ''')
        return self.cursor.fetchall() 