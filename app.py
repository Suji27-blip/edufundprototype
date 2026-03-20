from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import json
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'edufund_secret_key_2024'

# File paths
SCHOLARSHIP_FILE = 'scholarships.json'
USER_DATA_FILE = 'data/users.json'

# Ensure data folder and file exist
def ensure_data_files():
    # Create data folder if not exists
    if not os.path.exists('data'):
        os.makedirs('data')
        print("Created data folder")
    
    # Create users.json if not exists
    if not os.path.exists(USER_DATA_FILE):
        with open(USER_DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump([], f)
        print("Created users.json file")

# Call this when app starts
ensure_data_files()

# Load scholarships from JSON file
def load_scholarships():
    try:
        if os.path.exists(SCHOLARSHIP_FILE):
            with open(SCHOLARSHIP_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            print(f"Warning: {SCHOLARSHIP_FILE} not found!")
            return []
    except Exception as e:
        print(f"Error loading scholarships: {e}")
        return []

# Load users
def load_users():
    try:
        if os.path.exists(USER_DATA_FILE):
            with open(USER_DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            return []
    except Exception as e:
        print(f"Error loading users: {e}")
        return []

# Save users
def save_users(users):
    try:
        with open(USER_DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(users, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(users)} users")
        return True
    except Exception as e:
        print(f"Error saving users: {e}")
        return False

# AI Matching Algorithm
def match_scholarships(student_profile, scholarships):
    recommendations = []
    
    for scholarship in scholarships:
        score = 0
        reasons = []
        
        # Academic Match (40%)
        student_percentage = student_profile.get('percentage', 0)
        required_percentage = scholarship.get('min_percentage', 0)
        
        if student_percentage >= required_percentage:
            score += 40
            reasons.append(f"✅ Your {student_percentage}% meets the {required_percentage}% requirement")
        else:
            reasons.append(f"❌ Need {required_percentage}% (Your: {student_percentage}%)")
        
        # Income Match (20%)
        student_income = student_profile.get('income', 0)
        income_limit = scholarship.get('income_limit', 999999)
        
        if student_income <= income_limit:
            score += 20
            reasons.append(f"✅ Family income ₹{student_income:,.0f} within limit ₹{income_limit:,.0f}")
        else:
            reasons.append(f"❌ Income exceeds ₹{income_limit:,.0f}")
        
        # Category Match (20%)
        student_category = student_profile.get('category', '')
        eligible_categories = scholarship.get('eligible_categories', ['ALL'])
        
        if student_category in eligible_categories or 'ALL' in eligible_categories:
            score += 20
            reasons.append(f"✅ {student_category} category is eligible")
        else:
            reasons.append(f"❌ {student_category} category not eligible")
        
        # Field Match (20%)
        student_field = student_profile.get('field', '')
        eligible_fields = scholarship.get('fields', ['ALL'])
        
        if student_field in eligible_fields or 'ALL' in eligible_fields:
            score += 20
            reasons.append(f"✅ {student_field} field matches")
        else:
            reasons.append(f"❌ {student_field} field not eligible")
        
        if score > 0:
            recommendations.append({
                'id': scholarship['id'],
                'name': scholarship['name'],
                'provider': scholarship['provider'],
                'amount': scholarship['amount'],
                'amount_value': scholarship.get('amount_value', 0),
                'deadline': scholarship['deadline'],
                'description': scholarship.get('description', ''),
                'documents': scholarship.get('documents', []),
                'apply_link': scholarship.get('apply_link', '#'),
                'score': score,
                'reasons': reasons
            })
    
    recommendations.sort(key=lambda x: x['score'], reverse=True)
    return recommendations

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/register')
def register_page():
    return render_template('register.html')

@app.route('/profile')
def profile_page():
    if 'user' not in session:
        return redirect(url_for('login_page'))
    return render_template('profile.html')

@app.route('/dashboard')
def dashboard_page():
    if 'user' not in session:
        return redirect(url_for('login_page'))
    return render_template('dashboard.html')

# API Routes
@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.json
        print(f"Registration attempt: {data.get('email')}")
        
        users = load_users()
        
        # Check if email already exists
        for user in users:
            if user.get('email') == data.get('email'):
                return jsonify({'success': False, 'message': 'Email already registered'})
        
        new_user = {
            'id': len(users) + 1,
            'name': data.get('name'),
            'email': data.get('email'),
            'password': data.get('password'),
            'created_at': datetime.now().isoformat()
        }
        
        users.append(new_user)
        
        if save_users(users):
            print(f"User registered successfully: {data.get('email')}")
            return jsonify({'success': True, 'message': 'Registration successful'})
        else:
            return jsonify({'success': False, 'message': 'Failed to save user data'})
            
    except Exception as e:
        print(f"Registration error: {e}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.json
        print(f"Login attempt: {data.get('email')}")
        
        users = load_users()
        
        for user in users:
            if user.get('email') == data.get('email') and user.get('password') == data.get('password'):
                session['user'] = user
                print(f"Login successful: {data.get('email')}")
                return jsonify({'success': True, 'message': 'Login successful'})
        
        return jsonify({'success': False, 'message': 'Invalid email or password'})
        
    except Exception as e:
        print(f"Login error: {e}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/api/logout', methods=['POST'])
def logout():
    session.pop('user', None)
    return jsonify({'success': True})

@app.route('/api/save_profile', methods=['POST'])
def save_profile():
    if 'user' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'})
    
    data = request.json
    session['student_profile'] = data
    
    return jsonify({'success': True, 'message': 'Profile saved'})

@app.route('/api/recommend', methods=['POST'])
def get_recommendations():
    if 'student_profile' not in session:
        return jsonify({'success': False, 'message': 'No profile found'})
    
    student_profile = session['student_profile']
    scholarships = load_scholarships()
    recommendations = match_scholarships(student_profile, scholarships)
    
    return jsonify({
        'success': True,
        'profile': student_profile,
        'recommendations': recommendations[:15]
    })

@app.route('/api/scholarship/<int:id>', methods=['GET'])
def get_scholarship(id):
    scholarships = load_scholarships()
    for scholarship in scholarships:
        if scholarship['id'] == id:
            return jsonify(scholarship)
    return jsonify({'error': 'Not found'}), 404

if __name__ == '__main__':
    print("Starting EDUFUND Application...")
    print(f"Scholarship file: {SCHOLARSHIP_FILE}")
    print(f"User data file: {USER_DATA_FILE}")
    app.run(debug=True)