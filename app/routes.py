from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, current_user, login_required
from app import db
from app.models import User, Item, Exchange
from app.forms import RegistrationForm, LoginForm, ItemForm, ExchangeForm
from werkzeug.utils import secure_filename
import os

def register_routes(app):
    
    @app.route('/')
    @app.route('/home')
    def home():
        search = request.args.get('search', '')
        category = request.args.get('category', '')
        
        query = Item.query.filter_by(status='активна')
        
        if search:
            query = query.filter(Item.title.contains(search))
        if category:
            query = query.filter_by(category=category)
        
        items = query.order_by(Item.created_at.desc()).all()
        return render_template('home.html', items=items, search=search, category=category)
    
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for('home'))
        
        form = RegistrationForm()
        if form.validate_on_submit():
            user = User(username=form.username.data, email=form.email.data)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash('Вітаємо! Ви успішно зареєструвалися.', 'success')
            return redirect(url_for('login'))
        
        return render_template('register.html', form=form)
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('home'))
        
        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(email=form.email.data).first()
            if user and user.check_password(form.password.data):
                login_user(user)
                flash('Ви успішно увійшли!', 'success')
                next_page = request.args.get('next')
                return redirect(next_page) if next_page else redirect(url_for('home'))
            else:
                flash('Невірний email або пароль.', 'danger')
        
        return render_template('login.html', form=form)
    
    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash('Ви вийшли з системи.', 'info')
        return redirect(url_for('home'))
    
    @app.route('/add_item', methods=['GET', 'POST'])
    @login_required
    def add_item():
        form = ItemForm()
        if form.validate_on_submit():
            filename = 'default.jpg'
            
            if form.photo.data:
                file = form.photo.data
                filename = secure_filename(file.filename)
                filename = f"{current_user.id}_{filename}"
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
            
            item = Item(
                title=form.title.data,
                description=form.description.data,
                category=form.category.data,
                condition=form.condition.data,
                photo=filename,
                user_id=current_user.id
            )
            db.session.add(item)
            db.session.commit()
            flash('Річ успішно додана!', 'success')
            return redirect(url_for('home'))
        
        return render_template('add_item.html', form=form)
    
    @app.route('/item/<int:item_id>')
    def item_detail(item_id):
        item = Item.query.get_or_404(item_id)
        return render_template('item_detail.html', item=item)
    
    @app.route('/edit_item/<int:item_id>', methods=['GET', 'POST'])
    @login_required
    def edit_item(item_id):
        item = Item.query.get_or_404(item_id)
        
        if item.user_id != current_user.id:
            flash('Ви не можете редагувати цю річ.', 'danger')
            return redirect(url_for('home'))
        
        form = ItemForm()
        
        if form.validate_on_submit():
            item.title = form.title.data
            item.description = form.description.data
            item.category = form.category.data
            item.condition = form.condition.data
            
            if form.photo.data:
                file = form.photo.data
                filename = secure_filename(file.filename)
                filename = f"{current_user.id}_{filename}"
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
                item.photo = filename
            
            db.session.commit()
            flash('Річ успішно оновлена!', 'success')
            return redirect(url_for('item_detail', item_id=item.id))
        
        elif request.method == 'GET':
            form.title.data = item.title
            form.description.data = item.description
            form.category.data = item.category
            form.condition.data = item.condition
        
        return render_template('edit_item.html', form=form, item=item)
    
    @app.route('/delete_item/<int:item_id>', methods=['POST'])
    @login_required
    def delete_item(item_id):
        item = Item.query.get_or_404(item_id)
        
        if item.user_id != current_user.id:
            flash('Ви не можете видалити цю річ.', 'danger')
            return redirect(url_for('home'))
        
        db.session.delete(item)
        db.session.commit()
        flash('Річ успішно видалена.', 'info')
        return redirect(url_for('my_items'))
    
    @app.route('/my_items')
    @login_required
    def my_items():
        items = Item.query.filter_by(user_id=current_user.id).order_by(Item.created_at.desc()).all()
        return render_template('my_items.html', items=items)
    
    @app.route('/mark_as_exchanged/<int:item_id>', methods=['POST'])
    @login_required
    def mark_as_exchanged(item_id):
        item = Item.query.get_or_404(item_id)
        
        if item.user_id != current_user.id:
            flash('Ви не можете змінити статус цієї речі.', 'danger')
            return redirect(url_for('home'))
        
        item.status = 'обміняна'
        db.session.commit()
        flash('Статус речі змінено на "обміняна".', 'success')
        return redirect(url_for('my_items'))
    
    # === НОВІ МАРШРУТИ ДЛЯ ОБМІНУ ===
    
    @app.route('/propose_exchange/<int:item_id>', methods=['GET', 'POST'])
    @login_required
    def propose_exchange(item_id):
        item = Item.query.get_or_404(item_id)
        
        # Перевірка, що це не своя річ
        if item.user_id == current_user.id:
            flash('Ви не можете запропонувати обмін на свою власну річ.', 'danger')
            return redirect(url_for('item_detail', item_id=item_id))
        
        # Перевірка, що річ активна
        if item.status != 'активна':
            flash('Ця річ вже обміняна.', 'danger')
            return redirect(url_for('item_detail', item_id=item_id))
        
        form = ExchangeForm()
        
        # Заповнити список своїх активних речей
        my_items = Item.query.filter_by(user_id=current_user.id, status='активна').all()
        form.sender_item_id.choices = [(item.id, item.title) for item in my_items]
        
        if not my_items:
            flash('У вас немає активних речей для обміну. Спочатку додайте річ.', 'warning')
            return redirect(url_for('add_item'))
        
        if form.validate_on_submit():
            # Перевірка, чи не існує вже така пропозиція
            existing = Exchange.query.filter_by(
                sender_id=current_user.id,
                receiver_id=item.user_id,
                sender_item_id=form.sender_item_id.data,
                receiver_item_id=item_id,
                status='pending'
            ).first()
            
            if existing:
                flash('Ви вже надіслали пропозицію обміну цієї речі.', 'warning')
                return redirect(url_for('item_detail', item_id=item_id))
            
            exchange = Exchange(
                sender_id=current_user.id,
                receiver_id=item.user_id,
                sender_item_id=form.sender_item_id.data,
                receiver_item_id=item_id,
                message=form.message.data
            )
            db.session.add(exchange)
            db.session.commit()
            
            flash('Пропозицію обміну надіслано!', 'success')
            return redirect(url_for('item_detail', item_id=item_id))
        
        return render_template('propose_exchange.html', form=form, item=item)
    
    @app.route('/exchanges')
    @login_required
    def exchanges():
        # Отримані пропозиції
        received = Exchange.query.filter_by(receiver_id=current_user.id).order_by(Exchange.created_at.desc()).all()
        
        # Надіслані пропозиції
        sent = Exchange.query.filter_by(sender_id=current_user.id).order_by(Exchange.created_at.desc()).all()
        
        return render_template('exchanges.html', received=received, sent=sent)
    
    @app.route('/accept_exchange/<int:exchange_id>', methods=['POST'])
    @login_required
    def accept_exchange(exchange_id):
        exchange = Exchange.query.get_or_404(exchange_id)
        
        if exchange.receiver_id != current_user.id:
            flash('Ви не можете прийняти цю пропозицію.', 'danger')
            return redirect(url_for('exchanges'))
        
        if exchange.status != 'pending':
            flash('Ця пропозиція вже оброблена.', 'warning')
            return redirect(url_for('exchanges'))
        
        # Оновити статус обміну
        exchange.status = 'accepted'
        
        # Позначити речі як обміняні
        exchange.sender_item.status = 'обміняна'
        exchange.receiver_item.status = 'обміняна'
        
        db.session.commit()
        
        flash('Обмін прийнято! Зв\'яжіться з користувачем для деталей.', 'success')
        return redirect(url_for('exchanges'))
    
    @app.route('/reject_exchange/<int:exchange_id>', methods=['POST'])
    @login_required
    def reject_exchange(exchange_id):
        exchange = Exchange.query.get_or_404(exchange_id)
        
        if exchange.receiver_id != current_user.id:
            flash('Ви не можете відхилити цю пропозицію.', 'danger')
            return redirect(url_for('exchanges'))
        
        if exchange.status != 'pending':
            flash('Ця пропозиція вже оброблена.', 'warning')
            return redirect(url_for('exchanges'))
        
        exchange.status = 'rejected'
        db.session.commit()
        
        flash('Пропозицію відхилено.', 'info')
        return redirect(url_for('exchanges'))
    
    @app.route('/cancel_exchange/<int:exchange_id>', methods=['POST'])
    @login_required
    def cancel_exchange(exchange_id):
        exchange = Exchange.query.get_or_404(exchange_id)
        
        if exchange.sender_id != current_user.id:
            flash('Ви не можете скасувати цю пропозицію.', 'danger')
            return redirect(url_for('exchanges'))
        
        if exchange.status != 'pending':
            flash('Ця пропозиція вже оброблена.', 'warning')
            return redirect(url_for('exchanges'))
        
        db.session.delete(exchange)
        db.session.commit()
        
        flash('Пропозицію скасовано.', 'info')
        return redirect(url_for('exchanges'))