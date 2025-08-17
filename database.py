import mysql.connector
from passlib.hash import pbkdf2_sha256
from datetime import datetime

class ATMDatabase:
    def __init__(self):
        self.conn = mysql.connector.connect(
            host='localhost',         # Change as needed
            user='root',              # Change as needed
            password='Kamran2002@',   # Change as needed
            database='atm_db'         # Change as needed
        )
        self.cursor = self.conn.cursor(buffered=True)
        self.init_database()

    def delete_user_by_phone(self, phone):
        # Find the user's id
        self.cursor.execute("SELECT id FROM users WHERE phone = %s", (phone,))
        result = self.cursor.fetchone()
        if not result:
            print("No user found with that phone number.")
            return
        user_id = result[0]
        # Delete all transactions for this user
        self.cursor.execute("DELETE FROM transactions WHERE user_id = %s", (user_id,))
        # Delete the user
        self.cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        self.conn.commit()
        print(f"User with phone {phone} and all their transactions have been deleted.")

    def init_database(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100),
                phone VARCHAR(20) UNIQUE,
                pin VARCHAR(255),
                fingerprint_id VARCHAR(100),
                face_id VARCHAR(100),
                balance DECIMAL(12,2),
                last_login DATETIME
            )
        ''')
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                type VARCHAR(50) NOT NULL,
                amount DECIMAL(12,2) NOT NULL,
                balance DECIMAL(12,2) NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                details TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        self.conn.commit()

    def _user_to_dict(self, row):
        return {
            'id': row[0],
            'name': row[1],
            'phone': row[2],
            'pin': row[3],
            'fingerprint_id': row[4],
            'face_id': row[5],
            'balance': float(row[6]) if row[6] is not None else 0.0,
            'last_login': row[7]
        }

    def register_user(self, name, phone, pin, fingerprint_id=None, face_id=None, initial_balance=0.0):
        try:
            if not name or not phone or not pin:
                raise ValueError("Name, phone, and PIN are required")
            if not phone.isdigit() or len(phone) < 10:
                raise ValueError("Phone number must be at least 10 digits")
            if not pin.isdigit() or len(pin) != 4:
                raise ValueError("PIN must be exactly 4 digits")
            if initial_balance < 0:
                raise ValueError("Initial balance cannot be negative")
            pin_hash = pbkdf2_sha256.hash(pin)
            self.cursor.execute('''
                INSERT INTO users (name, phone, pin, fingerprint_id, face_id, balance)
                VALUES (%s, %s, %s, %s, %s, %s)
            ''', (name, phone, pin_hash, fingerprint_id, face_id, initial_balance))
            self.conn.commit()
            return self.cursor.lastrowid
        except mysql.connector.IntegrityError:
            raise ValueError("Phone number already registered")

    def get_user_by_face(self, face_id):
        if not face_id:
            return None
        self.cursor.execute('SELECT * FROM users WHERE face_id = %s', (face_id,))
        user = self.cursor.fetchone()
        return self._user_to_dict(user) if user else None

    def get_user_by_fingerprint(self, fingerprint_id):
        self.cursor.execute('SELECT * FROM users WHERE fingerprint_id = %s', (fingerprint_id,))
        row = self.cursor.fetchone()
        return self._user_to_dict(row) if row else None

    def get_user_by_phone(self, phone):
        self.cursor.execute('SELECT * FROM users WHERE phone = %s', (phone,))
        result = self.cursor.fetchone()
        if not result:
            return None
        return self._user_to_dict(result)

    def _log_security_event(self, user_id, event_type, details):
        self.cursor.execute("SELECT balance FROM users WHERE id = %s", (user_id,))
        row = self.cursor.fetchone()
        balance = float(row[0]) if row else 0.0
        self.cursor.execute('''
            INSERT INTO transactions (user_id, type, amount, balance, details)
            VALUES (%s, %s, %s, %s, %s)
        ''', (user_id, event_type, 0, balance, details))
        self.conn.commit()

    def log_failed_login(self, user_id):
        self._log_security_event(user_id, 'failed_login', 'Failed authentication attempt')

    def get_all_users(self):
        self.cursor.execute('SELECT * FROM users ORDER BY id DESC')
        users = self.cursor.fetchall()
        return [self._user_to_dict(user) for user in users] if users else []

    def verify_pin(self, user_id, pin):
        self.cursor.execute('SELECT pin FROM users WHERE id = %s', (user_id,))
        stored_pin_hash = self.cursor.fetchone()
        if stored_pin_hash:
            return pbkdf2_sha256.verify(pin, stored_pin_hash[0])
        return False

    def update_balance(self, user_id, amount, transaction_type):
        self.cursor.execute('SELECT balance FROM users WHERE id = %s', (user_id,))
        current_balance = float(self.cursor.fetchone()[0])
        new_balance = current_balance - amount if transaction_type == 'withdraw' else current_balance + amount
        self.cursor.execute('UPDATE users SET balance = %s WHERE id = %s', (new_balance, user_id))
        self.cursor.execute('''
            INSERT INTO transactions (user_id, type, amount, balance)
            VALUES (%s, %s, %s, %s)
        ''', (user_id, transaction_type, amount, new_balance))
        self.conn.commit()
        return new_balance

    def get_transaction_history(self, user_id, limit=10):
        self.cursor.execute('''
            SELECT type, amount, balance, timestamp
            FROM transactions
            WHERE user_id = %s
            ORDER BY timestamp DESC
            LIMIT %s
        ''', (user_id, limit))
        return self.cursor.fetchall()

    def update_last_login(self, user_id):
        self.cursor.execute('''
            UPDATE users 
            SET last_login = NOW()
            WHERE id = %s
        ''', (user_id,))
        self.conn.commit()