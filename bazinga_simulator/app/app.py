from flask import Flask, request, redirect, jsonify, render_template
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import User, db
from bot import set_admin_bot_join_room
from flask_socketio import SocketIO, send, emit, join_room, leave_room
import os
# setup app
app = Flask(__name__)

# config socket and wrap it
socketio = SocketIO(app)

# config the db and key
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD") or 'URUR'
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME") or "admin"

app.config['SECRET_KEY'] = os.environ.get("SECRET_KEY") or 'bazinga'
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get("DB_PATH") or "sqlite:///test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
users = {}
with app.app_context():
    db.create_all()

login_manager = LoginManager()
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id)) 



with app.app_context():
    db.create_all()

    admin_user = User.query.filter_by(username=ADMIN_USERNAME).first()
    if admin_user is None:
        admin_user = User(username=ADMIN_USERNAME)
        admin_user.set_password(ADMIN_PASSWORD)
        db.session.add(admin_user)
        db.session.commit()


#static files
@app.route('/robots.txt')
def serve_robots():
    return app.send_static_file('robots.txt')

@app.route('/')
def serve_index():
    return render_template('index.html')

@app.route('/login')
def serve_login():
    return render_template('login.html')

@app.route('/register')
def serve_register():
    return render_template('register.html')


@app.route('/converse')
def conversation():
    if not current_user.is_authenticated:
        return jsonify({"error": "please log in first"}), 403

    target_room = current_user.username
    is_admin = current_user.username == "admin"

    if is_admin and request.args.get("username"):
        target_room = request.args.get("username")

    return render_template(
        'converse.html',
        room=target_room,
        is_admin=is_admin
    )

@app.route('/flag')
def flag():
    if current_user.is_authenticated and current_user.username == 'admin':
        return app.send_static_file('flag.txt')
    return jsonify({"error" "not authorized"}), 403


# APIs

@app.route('/api/register', methods=["POST"])
def register_account():
    if current_user.is_authenticated: 
        # this should work
        return redirect('/')
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        if not username or not password:
            return jsonify({"error": "please input the parameters well"}), 400

        user = User(username=username)
        user.set_password(password)
 
        try:
            db.session.add(user)
            db.session.commit()
            # return redirect(url_for(''))
            return redirect('/')

        except Exception as e:
            db.session.rollback()
            error_msg = f' Registration failed: {str(e)}'
            return jsonify({"error": error_msg}), 500

    return jsonify({"error": "only POST method allowed"}), 401


@app.route('/api/login', methods= ['POST'])
def login():

    if current_user.is_authenticated:
        return redirect('/')
            
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user)
            return redirect('/')
        else:
            return jsonify({"error": "invalid username or password"}), 401

    return jsonify({"error": "invalid method type" }), 401

@app.route('/api/changepassword', methods = ['POST'])
def change_password():

    if request.method == 'POST':
        if current_user.is_authenticated:
            password = request.values.get('password')
            try:
                current_user.set_password(password)
                db.session.commit()
                return redirect('/')
            except Excpetion as e:
                db.session.rollback()
                error_msg = f' failed to changed password: {str(e)}'
                return jsonify({"error": error_msg}), 500
        return jsonify({"error": "not authenticated"}), 401
    return jsonify({"error: only post allowed"}), 403
            
@app.route('/logout')
def logout():
    if current_user.is_authenticated:
        logout_user()
        return redirect('/')
#websocket


@socketio.on('join_own_room')
def join_own_room():
    if not current_user.is_authenticated:
        return

    room = current_user.username
    users[request.sid] = room
    join_room(room)
    emit("message", f"{current_user.username} joined the room", to=room)

@socketio.on('admin_join_room')
def admin_join_room(data):
    if not current_user.is_authenticated:
        return

    if current_user.username != "admin":
        return

    room = data.get("room")
    if not room:
        return

    users[request.sid] = room
    join_room(room)
    emit("message", "admin: sup, i'm here, I want some bazingas on the chat", to=room)


@socketio.on('message')
def handle_message(data):
    username = users.get(request.sid, "Anonymous")
    emit("message", f"{username}: {data}", room=username)
    emit("message", f"SYSTEM: wait for admin to join", room=username)
    set_admin_bot_join_room(username)
    
@socketio.on('disconnect')
def handle_disconnect():
    username = users.get(request.sid, "Anonymous")
    emit("message", f"SYSTEM: someone has left the chat", room=username)
    username = users.pop(request.sid, "Anonymous")
    # you must be connected to retrieve the flag
    # the password will reset once you leave it
    admin_user = User.query.filter_by(username=ADMIN_USERNAME).first()
    if admin_user is None:
        admin_user = User(username=ADMIN_USERNAME)
        admin_user.set_password(ADMIN_PASSWORD)
        db.session.commit()

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0",allow_unsafe_werkzeug=True, port=1337, debug=False)
