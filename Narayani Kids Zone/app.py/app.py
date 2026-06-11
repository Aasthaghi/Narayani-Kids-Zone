from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
from datetime import datetime
import re

app = Flask(__name__)

# Initialize database
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            parent_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            child_name TEXT NOT NULL,
            child_age INTEGER NOT NULL,
            class_name TEXT NOT NULL,
            enrollment_date TEXT NOT NULL,
            status TEXT DEFAULT 'pending'
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/enroll', methods=['POST'])
def enroll():
    try:
        parent_name = request.form.get('parent_name')
        phone = request.form.get('phone')
        child_name = request.form.get('child_name')
        child_age = int(request.form.get('child_age'))
        class_name = request.form.get('class_name')
        
        # Validation
        if not parent_name or not phone or not child_name or not child_age or not class_name:
            return jsonify({'success': False, 'error': 'All fields are required'}), 400
        
        if not re.match(r'^[0-9]{10}$', phone):
            return jsonify({'success': False, 'error': 'Please enter a valid 10-digit phone number'}), 400
        
        if child_age < 1.5 or child_age > 6:
            return jsonify({'success': False, 'error': 'Child age must be between 1.5 and 6 years'}), 400
        
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute('''
            INSERT INTO enrollments (parent_name, phone, child_name, child_age, class_name, enrollment_date)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (parent_name, phone, child_name, child_age, class_name, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Enrollment submitted successfully! We will contact you within 24 hours.'})
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/stats')
def stats():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    c.execute("SELECT class_name, COUNT(*) FROM enrollments GROUP BY class_name")
    class_counts = dict(c.fetchall())
    
    conn.close()
    
    seats = {
        'Nursery': {'total': 18, 'filled': class_counts.get('Nursery', 0)},
        'LKG': {'total': 18, 'filled': class_counts.get('LKG', 0)},
        'UKG': {'total': 18, 'filled': class_counts.get('UKG', 0)}
    }
    
    for key in seats:
        seats[key]['available'] = seats[key]['total'] - seats[key]['filled']
    
    return jsonify(seats)

if __name__ == '__main__':
    app.run(debug=True)