from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
from pymongo import MongoClient
from config import Config
import json
import os
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)

try:
    client = MongoClient(app.config['MONGODB_URI'])
    db = client.flask_app
    collection = db.users
    client.admin.command('ping')
    print("Successfully connected to MongoDB Atlas!")
except Exception as e:
    print(f"Error connecting to MongoDB: {e}")

def load_backend_data():
    try:
        file_path = os.path.join('data', 'sample_data.json')
        with open(file_path, 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        return {"error": "Backend data file not found"}
    except json.JSONDecodeError:
        return {"error": "Invalid JSON format in backend file"}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api')
def api_route():
    data = load_backend_data()
    return jsonify(data)

@app.route('/submit', methods=['POST'])
def submit_data():
    try:
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        age = request.form.get('age', '').strip()
        city = request.form.get('city', '').strip()
        
        if not all([name, email, age, city]):
            flash('All fields are required!', 'error')
            return render_template('index.html')
        
        try:
            age = int(age)
            if age < 0 or age > 150:
                raise ValueError("Invalid age range")
        except ValueError:
            flash('Please enter a valid age (0-150)', 'error')
            return render_template('index.html')
        
        user_data = {
            'name': name,
            'email': email,
            'age': age,
            'city': city,
            'created_at': datetime.now()
        }
        
        result = collection.insert_one(user_data)
        
        if result.inserted_id:
            return redirect(url_for('success'))
        else:
            flash('Failed to save data. Please try again.', 'error')
            return render_template('index.html')
            
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return render_template('index.html')

@app.route('/success')
def success():
    return render_template('success.html')

@app.route('/view_data')
def view_data():
    try:
        users = list(collection.find({}, {'_id': 0}))
        return jsonify(users)
    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == '__main__':
    os.makedirs('data', exist_ok=True)
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)
