from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import mysql.connector
from mysql.connector import Error
import bcrypt
import re
import os
from datetime import datetime
from ai_converter import HybridCodeConverter
from config import ai_config
from ai_converter import HybridCodeConverter
from config import ai_config

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'database': 'code_converter',
    'user': 'root',
    'password': 'Vaibhav2504'  # Change this to your MySQL password
}

class DatabaseManager:
    @staticmethod
    def get_connection():
        try:
            connection = mysql.connector.connect(**DB_CONFIG)
            return connection
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            return None
    
    @staticmethod
    def init_database():
        try:
            connection = mysql.connector.connect(
                host=DB_CONFIG['host'],
                user=DB_CONFIG['user'],
                password=DB_CONFIG['password']
            )
            cursor = connection.cursor()
            
            # Create database if not exists
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
            cursor.execute(f"USE {DB_CONFIG['database']}")
            
            # Create users table
            create_table_query = """
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
            cursor.execute(create_table_query)
            connection.commit()
            
            cursor.close()
            connection.close()
            print("Database initialized successfully")
            
        except Error as e:
            print(f"Error initializing database: {e}")

class UserDAO:
    @staticmethod
    def create_user(username, email, password):
        connection = DatabaseManager.get_connection()
        if not connection:
            return False
        
        try:
            cursor = connection.cursor()
            password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
            
            query = "INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)"
            cursor.execute(query, (username, email, password_hash))
            connection.commit()
            
            cursor.close()
            connection.close()
            return True
            
        except Error as e:
            print(f"Error creating user: {e}")
            return False
    
    @staticmethod
    def authenticate_user(username, password):
        connection = DatabaseManager.get_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor()
            query = "SELECT id, username, password_hash FROM users WHERE username = %s"
            cursor.execute(query, (username,))
            user = cursor.fetchone()
            
            cursor.close()
            connection.close()
            
            if user and bcrypt.checkpw(password.encode('utf-8'), user[2].encode('utf-8')):
                return {'id': user[0], 'username': user[1]}
            return None
            
        except Error as e:
            print(f"Error authenticating user: {e}")
            return None
    
    @staticmethod
    def user_exists(username, email):
        connection = DatabaseManager.get_connection()
        if not connection:
            return True  # Assume exists to be safe
        
        try:
            cursor = connection.cursor()
            query = "SELECT COUNT(*) FROM users WHERE username = %s OR email = %s"
            cursor.execute(query, (username, email))
            count = cursor.fetchone()[0]
            
            cursor.close()
            connection.close()
            return count > 0
            
        except Error as e:
            print(f"Error checking user existence: {e}")
            return True

# Initialize the hybrid converter
converter = HybridCodeConverter()

# Initialize the hybrid converter
converter = HybridCodeConverter()

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('main'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required', 'error')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long', 'error')
            return render_template('register.html')
        
        if UserDAO.user_exists(username, email):
            flash('Username or email already exists', 'error')
            return render_template('register.html')
        
        if UserDAO.create_user(username, email, password):
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Registration failed. Please try again.', 'error')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = UserDAO.authenticate_user(username, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Login successful!', 'success')
            return redirect(url_for('main'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))

@app.route('/main')
def main():
    if 'user_id' not in session:
        flash('Please login to access the converter', 'error')
        return redirect(url_for('login'))
    
    # Check available AI providers
    available_providers = []
    if ai_config.has_openai:
        available_providers.append('OpenAI GPT-4')
    if ai_config.has_anthropic:
        available_providers.append('Anthropic Claude')
    if ai_config.has_google:
        available_providers.append('Google Gemini')
    
    return render_template('main.html', 
                         username=session['username'],
                         has_ai=ai_config.has_any_api,
                         available_providers=available_providers)
    available_providers = []
    if ai_config.has_openai:
        available_providers.append('OpenAI GPT-4')
    if ai_config.has_anthropic:
        available_providers.append('Anthropic Claude')
    if ai_config.has_google:
        available_providers.append('Google Gemini')
    
    return render_template('main.html', 
                         username=session['username'],
                         has_ai=ai_config.has_any_api,
                         available_providers=available_providers)


@app.route('/convert', methods=['POST'])
def convert():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    data = request.get_json()
    source_code = data.get('source_code', '')
    conversion_type = data.get('conversion_type', '')
    use_ai = data.get('use_ai', True)

    if not source_code.strip():
        return jsonify({'error': 'Please enter some code to convert'})

    try:
        result = converter.convert_code(source_code, conversion_type, use_ai)

        if result['success']:
            return jsonify({
                'converted_code': result['converted_code'],
                'explanation': result.get('explanation', ''),
                'provider': result.get('provider', 'Unknown')
            })
        else:
            return jsonify({'error': result['error']})

    except Exception as e:
        return jsonify({'error': f'Conversion failed: {str(e)}'})


@app.route('/api_status')
def api_status():
    """Return the status of available AI APIs"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    return jsonify({
        'openai': ai_config.has_openai,
        'anthropic': ai_config.has_anthropic,
        'google': ai_config.has_google,
        'has_any': ai_config.has_any_api
    })
if __name__ == "__main__":
    # Initialize the database before starting server
    DatabaseManager.init_database()

    # Start Flask app
    app.run(debug=True)
