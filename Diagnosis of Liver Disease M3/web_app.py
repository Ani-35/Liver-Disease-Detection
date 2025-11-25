from flask import Flask ,render_template,request,jsonify,session
from flask import Flask, render_template, url_for, request ,redirect
import sqlite3
import pandas as pd
import numpy as np


app = Flask(__name__)
app.secret_key = 'supersecretkey'



def get_db_connection():
    try:
        conn = sqlite3.connect('mydb.db')
        cursor = conn.cursor()

        # Create the 'users' table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                datetime TEXT NOT NULL
            )
        ''')

        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as e:
        print(f"Database connection failed: {e}")
        return None
    


@app.route('/')
def index():
    if 'user_id' in session:
        return render_template('home.html')

    return render_template('index.html')

@app.route('/register')
def register():

    return render_template('register.html')

@app.route('/add_user', methods=['POST'])
def add_user():
    try:
        from datetime import datetime
        username = request.form['name']
        print(username)
        email = request.form['email']
        password = request.form['password']
        datetime_now = datetime.now().isoformat()

        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute('INSERT INTO users (username, email, password, datetime) VALUES (?, ?, ?, ?)',
                           (username, email, password, datetime_now))
            conn.commit()
            conn.close()
            return redirect(url_for('index'))
        else:
            return jsonify({'status': 'failed', 'error': 'Database connection failed'})
    except Exception as e:
        print(f"Error in add_user: {e}")
        return jsonify({'status': 'failed', 'error': str(e)})
    
def validate(username, password):
    try:
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
            user = cursor.fetchone()
            conn.close()

            if user and user['password'] == password:
                return True, username
        return False, username
    except sqlite3.Error as e:
        print(f"Database error during validation: {e}")
        return False, username
    

@app.route('/verify_user', methods=['POST', 'GET'])
def login():
    try:
        if request.method == 'POST':
            username = request.form['username']
            password = request.form['password']

            completion, username = validate(username, password)
            if completion:
                conn = get_db_connection()
                if conn:
                    cursor = conn.cursor()
                    cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
                    user = cursor.fetchone()
                    conn.close()

                    if user:
                        session['user_id'] = user['id']
                        session['user_name']=username
                        session['logged_in'] = True
                        return redirect(url_for('index'))
                return  render_template('index.html', error = 'User not found')
            return render_template('index.html', error = 'Invalid credentials')
        else:
            render_template('index.html')
    except Exception as E:
        return render_template('index.html',error=E)

import joblib
mdl=joblib.load("./liver_model/etc_classifier_liver.jb")

import pickle 
with open("liver_model/standard_scaler_liver.pkl","rb") as file:
    sc_loaded=pickle.load(file)



@app.route('/liver_prediction',methods=['POST'])
def liver_prediction():

    # Retrieve form data
    age = request.form.get('Age')
    gender = request.form.get('Gender')
    total_bilirubin = request.form.get('Total_Bilirubin')
    direct_bilirubin = request.form.get('Direct_Bilirubin')
    alkaline_phosphatase = request.form.get('Alkaline_Phosphatase')
    alamine_aminotransferase = request.form.get('Alamine_Aminotransferase')
    aspartate_aminotransferase = request.form.get('Aspartate_Aminotransferase')
    total_proteins = request.form.get('Total_Proteins')
    albumin = request.form.get('Albumin')
    albumin_globulin_ratio = request.form.get('Albumin_and_Globulin_Ratio')


    data = {
        'Age': [age],
        'Gender': [gender],
        'Total_Bilirubin': [total_bilirubin],
        'Direct_Bilirubin': [direct_bilirubin],
        'Alkaline_Phosphotase': [alkaline_phosphatase],
        'Alamine_Aminotransferase': [alamine_aminotransferase],
        'Aspartate_Aminotransferase': [aspartate_aminotransferase],
        'Total_Protiens': [total_proteins],
        'Albumin': [albumin],
        'Albumin_and_Globulin_Ratio': [albumin_globulin_ratio]
    }
    # Prepare the data in the desired order
    # df=pd.DataFrame(data)
    print("ordered_data",data)
    features=np.array([[age, gender, total_bilirubin, direct_bilirubin,alkaline_phosphatase, alamine_aminotransferase,aspartate_aminotransferase, total_proteins, albumin,albumin_globulin_ratio]])
    

    test1_sc=sc_loaded.transform(features)
    print(test1_sc)
    prediction=mdl.predict(test1_sc)
    print(prediction)
    if prediction == 0 :
        result='No'
    else :
        result='Yes'

    return render_template('liver_result.html',result=result)



@app.route('/form')
def form_2():
    if 'user_id' in session:
        return render_template('form.html')

    return render_template('index.html')
    

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    session.pop('user_id', None)

    return redirect(url_for('index'))

if __name__ == '__main__':
   app.run(debug = False , port='8080' )
