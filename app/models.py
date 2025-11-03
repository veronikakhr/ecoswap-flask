from app import db, login_manager
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    items = db.relationship('Item', backref='owner', lazy=True, cascade='all, delete-orphan')
    
    # Пропозиції обміну, які відправив користувач
    sent_exchanges = db.relationship('Exchange', foreign_keys='Exchange.sender_id', 
                                     backref='sender', lazy=True, cascade='all, delete-orphan')
    
    # Пропозиції обміну, які отримав користувач
    received_exchanges = db.relationship('Exchange', foreign_keys='Exchange.receiver_id', 
                                         backref='receiver', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'

class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    condition = db.Column(db.String(50), nullable=False)
    photo = db.Column(db.String(200), default='default.jpg')
    status = db.Column(db.String(20), default='активна')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    def __repr__(self):
        return f'<Item {self.title}>'

class Exchange(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    sender_item_id = db.Column(db.Integer, db.ForeignKey('item.id'), nullable=False)
    receiver_item_id = db.Column(db.Integer, db.ForeignKey('item.id'), nullable=False)
    message = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')  # pending, accepted, rejected
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    sender_item = db.relationship('Item', foreign_keys=[sender_item_id])
    receiver_item = db.relationship('Item', foreign_keys=[receiver_item_id])
    
    def __repr__(self):
        return f'<Exchange {self.id}>'