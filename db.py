import mysql.connector
from mysql.connector import errorcode
from config.db_config import DB_CONFIG
import abc  # For abstraction
import hashlib  # For password hashing

# Abstract base class for database operations (Abstraction and Inheritance)
class BaseDatabase(abc.ABC):
    def __init__(self, config):
        self.__config = config  # Encapsulation: Private config

    @property
    def config(self):
        """Encapsulated getter for config."""
        return self.__config

    @abc.abstractmethod
    def connect(self):
        """Abstract method to establish connection (Polymorphism: subclasses override)."""
        pass

    @abc.abstractmethod
    def execute_query(self, query, params=None):
        """Abstract method for executing queries (Polymorphism)."""
        pass

# Database class inherits from BaseDatabase (Inheritance)
class Database(BaseDatabase):
    def __init__(self):
        super().__init__(DB_CONFIG)
        self.__conn = None  # Encapsulation: Private connection
        self.__cursor = None  # Encapsulation: Private cursor
        self.connect()  # Establish connection on init

    @property
    def conn(self):
        """Encapsulated getter for connection."""
        return self.__conn

    @property
    def cursor(self):
        """Encapsulated getter for cursor."""
        return self.__cursor

    # ---------------- NEW FIX ----------------
    def commit(self):
        """Public method to commit the current transaction."""
        if self.__conn:
            self.__conn.commit()
    # -----------------------------------------

    # Override abstract method (Polymorphism)
    def connect(self):
        """Establish database connection and initialize schema."""
        try:
            cfg = self.config.copy()
            db_name = cfg.pop('database')
            self.__conn = mysql.connector.connect(**cfg)
            self.__conn.autocommit = True
            self.__cursor = self.__conn.cursor(dictionary=True)
            # Create database if not exists
            self.__cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}`")
            self.__cursor.execute(f"USE `{db_name}`")
            self.__create_tables()  # Private method for table creation
        except mysql.connector.Error as err:
            raise SystemExit(f"Database connection error: {err}")

    # Override abstract method (Polymorphism)
    def execute_query(self, query, params=None):
        """Execute a query with optional parameters."""
        try:
            if params:
                self.__cursor.execute(query, params)
            else:
                self.__cursor.execute(query)
            return self.__cursor.fetchall()
        except mysql.connector.Error as e:
            raise Exception(f"Query execution error: {e}")

    # Private method for table creation (Encapsulation)
    def __create_tables(self):
        """Private method to create database tables."""
        try:
            self.__cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(64) UNIQUE,
                password_hash VARCHAR(128),
                fullname VARCHAR(128)
            )
            """)
            self.__cursor.execute("""
            CREATE TABLE IF NOT EXISTS treatments (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(128),
                description TEXT,
                price DECIMAL(10,2)
            )
            """)
            self.__cursor.execute("""
            CREATE TABLE IF NOT EXISTS patients (
                id INT AUTO_INCREMENT PRIMARY KEY,
                first_name VARCHAR(64),
                last_name VARCHAR(64),
                age INT,
                gender VARCHAR(16),
                contact VARCHAR(64),
                address TEXT
            )
            """)
            self.__cursor.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                id INT AUTO_INCREMENT PRIMARY KEY,
                patient_id INT,
                treatment_id INT,
                appt_datetime DATETIME,
                status VARCHAR(32),
                FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE SET NULL,
                FOREIGN KEY (treatment_id) REFERENCES treatments(id) ON DELETE SET NULL
            )
            """)
            self.__cursor.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INT AUTO_INCREMENT PRIMARY KEY,
                patient_id INT,
                appointment_id INT,
                treatment_id INT,
                amount DECIMAL(10,2),
                status VARCHAR(32),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE SET NULL,
                FOREIGN KEY (appointment_id) REFERENCES appointments(id) ON DELETE SET NULL,
                FOREIGN KEY (treatment_id) REFERENCES treatments(id) ON DELETE SET NULL
            )
            """)
            self.__seed_default_admin()  # Private method for seeding
        except mysql.connector.Error as e:
            raise Exception(f"Table creation error: {e}")

    # Private method for seeding admin (Encapsulation)
    def __seed_default_admin(self):
        """Private method to seed default admin user."""
        try:
            self.__cursor.execute("SELECT COUNT(*) AS cnt FROM users")
            count = self.__cursor.fetchone().get('cnt', 0)
            if count == 0:
                pw = hashlib.sha256('delima'.encode()).hexdigest()
                self.__cursor.execute("INSERT INTO users (username,password_hash,fullname) VALUES (%s,%s,%s)",
                                      ('alyza', pw, 'Administrator'))
        except mysql.connector.Error as e:
            raise Exception(f"Seeding error: {e}")
