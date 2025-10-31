from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_socketio import SocketIO, join_room, emit
from werkzeug.security import generate_password_hash, check_password_hash
from forms import RegisterForm, LoginForm
from models import db, User, Message, Room
import os

app = Flask(__name__, template_folder=os.path.abspath("E:/FLASK/Chatbot_F/templates"))

app.config['SECRET_KEY'] = "ydgfcjhavducbwje67835r3"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize DB
db.init_app(app)

# Login Manager
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# SocketIO
socketio = SocketIO(app, manage_session=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Home page
@app.route('/')
def index():
    return render_template('index.html')

# Registration
@app.route('/register', methods=['GET','POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        hashed_pw = generate_password_hash(form.password.data)
        user = User(username=form.username.data, password=hashed_pw)
        db.session.add(user)
        db.session.commit()
        flash('Account created successfully!')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

# Login
@app.route('/login', methods=['GET','POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            return redirect(url_for('chat'))
        flash('Invalid username or password')
    return render_template('login.html', form=form)

# Chat page
@app.route('/chat')
@login_required
def chat():
    rooms = Room.query.all()  # All rooms
    return render_template('chat.html', username=current_user.username, rooms=rooms)

# Socket.IO events
@socketio.on('join')
def handle_join(data):
    room = data['room']
    join_room(room)
    emit('message', {'username':'System','msg':f"{data['username']} joined {room}."}, room=room)

@socketio.on('send_message')
def handle_message(data):
    msg = Message(username=data['username'], room=data['room'], message=data['msg'])
    db.session.add(msg)
    db.session.commit()
    emit('message', data, room=data['room'])

# User logout
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.')
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    socketio.run(app, debug=True)
