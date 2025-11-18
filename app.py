from flask import Flask, render_template,request,url_for,redirect,session
from flask import jsonify

from pymongo import MongoClient
import bcrypt
import subprocess

app = Flask(__name__)
app.secret_key = "testing"

#connecting Mongo DB database
def MongoDB():
    client = MongoClient("mongodb+srv://admin:5Fl9LbioClV3cnt3@cluster0.qiz5dpw.mongodb.net/?retryWrites=true&w=majority")
    db = client.get_database('total_records')
    records = db.register
    return records
records = MongoDB()


# route for the home page
@app.route("/", methods=['post', 'get'])
def home():
    return render_template('home.html')


#assigning URLs to have a particular route 
@app.route("/register", methods=['post', 'get'])
def register():
    message = ''
    #if method post in index
    if "email" in session:
        return redirect(url_for("registered"))
    if request.method == "POST":
        user = request.form.get("fullname")
        email = request.form.get("email")
        password1 = request.form.get("password1")
        password2 = request.form.get("password2")
        #if found in database showcase that it's found 
        user_found = records.find_one({"name": user})
        email_found = records.find_one({"email": email})
        if user_found:
            message = 'There already is a user by that name'
            return render_template('register.html', message=message)
        if email_found:
            message = 'This email already exists in database'
            return render_template('register.html', message=message)
        if password1 != password2:
            message = 'Passwords should match!'
            return render_template('register.html', message=message)
        else:
            #hash the password and encode it
            hashed = bcrypt.hashpw(password2.encode('utf-8'), bcrypt.gensalt())
            #assing them in a dictionary in key value pairs
            user_input = {'name': user, 'email': email, 'password': hashed}
            #insert it in the record collection
            records.insert_one(user_input)
            
            #find the new created account and its email
            user_data = records.find_one({"email": email})
            new_email = user_data['email']
            #if registered redirect to logged in as the registered user
            return render_template('registered.html', email=new_email)
    return render_template('register.html')

@app.route("/login", methods=["POST", "GET"])
def login():
    message = 'Please login to your account'
    if "email" in session:
        return redirect(url_for("logged_in"))

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        #check if email exists in database
        email_found = records.find_one({"email": email})
        if email_found:
            email_val = email_found['email']
            passwordcheck = email_found['password']
            #encode the password and check if it matches
            if bcrypt.checkpw(password.encode('utf-8'), passwordcheck):
                session["email"] = email_val
                return redirect(url_for('logged_in'))
            else:
                if "email" in session:
                    return redirect(url_for("logged_in"))
                message = 'Wrong password'
                return render_template('login.html', message=message)
        else:
            message = 'Email not found'
            return render_template('login.html', message=message)
    return render_template('login.html', message=message)

@app.route('/logged_in')
def logged_in():
    if "email" in session:
        email = session["email"]
        return render_template('logged_in.html', email=email)
    else:
        return redirect(url_for("login"))
    

@app.route('/registered')
def registered():
    if "email" in session:
        email = session["email"]
        return render_template('registered.html', email=email)
    else:
        return redirect(url_for("register"))





@app.route("/logout", methods=["POST", "GET"])
def logout():
    if "email" in session:
        session.pop("email", None)
        return render_template("signout.html")
    else:
        return render_template('home.html')
    



@app.route('/games_dashboard', methods=["POST", "GET"])
def games_dashboard():
    return render_template('games_dashboard.html')



#game1
@app.route('/run_memory_game', methods=["POST", "GET"])
def run_memory_game():
    try:
        subprocess.run(['python', 'memory_game/main.py']) 
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

#game2
@app.route('/run_tetris_game', methods=["POST", "GET"])
def run_tetris_game():
    try:
        subprocess.run(['python', 'tetris_game/tmain.py'])  
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
    
#webcam
@app.route('/webcam', methods=["POST", "GET"])
def webcam():
    return render_template('webcam.html')


if __name__ == "__main__":
  app.run(debug=True, host='0.0.0.0', port=5000)

#Register html -> index.html--register.html
# New home page html -> Name= a_start.html
