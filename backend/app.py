from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
import random
import os
import logging
from datetime import datetime, timedelta

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app, supports_credentials=True)

basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'drift_bottle.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'drift_bottle_secret_key_2024'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = False

db = SQLAlchemy(app)
jwt = JWTManager(app)

FISH_LIMIT_MINUTES = 1

@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return jsonify({'message': 'Token已过期，请重新登录'}), 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    logger.error(f"Invalid token error: {error}")
    return jsonify({'message': 'Token无效，请重新登录'}), 401

@jwt.unauthorized_loader
def missing_token_callback(error):
    logger.error(f"Missing token error: {error}")
    return jsonify({'message': '缺少Token，请先登录'}), 401

@jwt.revoked_token_loader
def revoked_token_callback(jwt_header, jwt_payload):
    return jsonify({'message': 'Token已被撤销'}), 401


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_fish_time = db.Column(db.DateTime, nullable=True)


class Bottle(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original_content = db.Column(db.Text, nullable=False)
    current_content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    is_available = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    picked_at = db.Column(db.DateTime, nullable=True)
    picked_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    conversation_id = db.Column(db.Integer, db.ForeignKey('conversation.id'), nullable=True)


class BottleMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bottle_id = db.Column(db.Integer, db.ForeignKey('bottle.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    bottle = db.relationship('Bottle', backref='messages')


class Conversation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bottle_id = db.Column(db.Integer, db.ForeignKey('bottle.id'), nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    is_deleted_by_sender = db.Column(db.Boolean, default=False)
    is_deleted_by_receiver = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    bottle = db.relationship('Bottle', backref='conversation', uselist=False)
    messages = db.relationship('Message', backref='conversation', lazy='dynamic', order_by='Message.created_at')


class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(db.Integer, db.ForeignKey('conversation.id'), nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'message': '用户名和密码不能为空'}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({'message': '用户名已存在'}), 400

    user = User(
        username=username,
        password_hash=generate_password_hash(password)
    )
    db.session.add(user)
    db.session.commit()

    return jsonify({'message': '注册成功'}), 201


@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    user = User.query.filter_by(username=username).first()

    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({'message': '用户名或密码错误'}), 401

    access_token = create_access_token(identity={'id': user.id, 'username': username})
    return jsonify({'access_token': access_token, 'username': username}), 200


@app.route('/api/throw', methods=['POST'])
@jwt_required()
def throw_bottle():
    current_user = get_jwt_identity()
    data = request.get_json()
    content = data.get('content')

    if not content or not content.strip():
        return jsonify({'message': '漂流瓶内容不能为空'}), 400

    bottle = Bottle(
        original_content=content.strip(),
        current_content=content.strip(),
        user_id=current_user['id']
    )
    db.session.add(bottle)
    db.session.commit()

    return jsonify({'message': '漂流瓶已扔出', 'bottle_id': bottle.id}), 201


@app.route('/api/fish', methods=['GET'])
@jwt_required()
def fish_bottle():
    current_user = get_jwt_identity()
    user_id = current_user['id']
    
    user = User.query.get(user_id)
    
    if user.last_fish_time:
        time_diff = datetime.utcnow() - user.last_fish_time
        if time_diff < timedelta(minutes=FISH_LIMIT_MINUTES):
            remaining_seconds = int(FISH_LIMIT_MINUTES * 60 - time_diff.total_seconds())
            return jsonify({
                'message': f'打捞过于频繁，请等待 {remaining_seconds} 秒后再试',
                'success': False,
                'retry_after': remaining_seconds
            }), 200

    if random.random() < 0.5:
        user.last_fish_time = datetime.utcnow()
        db.session.commit()
        return jsonify({'message': '很遗憾，打捞失败了，再试一次吧！', 'success': False}), 200

    available_bottles = Bottle.query.filter_by(
        is_available=True
    ).filter(Bottle.user_id != user_id).all()

    if not available_bottles:
        user.last_fish_time = datetime.utcnow()
        db.session.commit()
        return jsonify({'message': '海里暂时没有漂流瓶，再等等吧！', 'success': False}), 200

    bottle = random.choice(available_bottles)
    
    rows_updated = Bottle.query.filter_by(
        id=bottle.id,
        is_available=True
    ).update({
        'is_available': False,
        'picked_at': datetime.utcnow(),
        'picked_by': user_id
    })
    
    user.last_fish_time = datetime.utcnow()
    db.session.commit()
    
    if rows_updated == 0:
        return jsonify({'message': '瓶子被别人抢先捞走了，再试一次吧！', 'success': False}), 200

    updated_bottle = Bottle.query.get(bottle.id)
    
    messages = []
    for msg in updated_bottle.messages:
        msg_user = User.query.get(msg.user_id)
        messages.append({
            'id': msg.id,
            'content': msg.content,
            'username': msg_user.username if msg_user else '未知用户',
            'created_at': msg.created_at.strftime('%Y-%m-%d %H:%M')
        })
    
    return jsonify({
        'message': '恭喜你，打捞成功！',
        'success': True,
        'bottle': {
            'id': updated_bottle.id,
            'content': updated_bottle.current_content,
            'original_content': updated_bottle.original_content,
            'created_at': updated_bottle.created_at.strftime('%Y-%m-%d %H:%M'),
            'messages': messages
        }
    }), 200


@app.route('/api/stats', methods=['GET'])
@jwt_required()
def get_stats():
    current_user = get_jwt_identity()
    user_id = current_user['id']

    thrown_count = Bottle.query.filter_by(user_id=user_id).count()
    picked_count = Bottle.query.filter_by(picked_by=user_id).count()
    available_count = Bottle.query.filter_by(is_available=True).count()
    
    conversation_count = Conversation.query.filter(
        db.or_(
            db.and_(Conversation.sender_id == user_id, Conversation.is_deleted_by_sender == False),
            db.and_(Conversation.receiver_id == user_id, Conversation.is_deleted_by_receiver == False)
        )
    ).count()

    return jsonify({
        'thrown': thrown_count,
        'picked': picked_count,
        'available': available_count,
        'conversations': conversation_count
    }), 200


@app.route('/api/throw_back', methods=['POST'])
@jwt_required()
def throw_back_bottle():
    current_user = get_jwt_identity()
    user_id = current_user['id']
    data = request.get_json()
    
    bottle_id = data.get('bottle_id')
    message_content = data.get('message', '').strip()
    
    if not bottle_id:
        return jsonify({'message': '缺少漂流瓶ID'}), 400
    
    bottle = Bottle.query.get(bottle_id)
    if not bottle:
        return jsonify({'message': '漂流瓶不存在'}), 404
    
    if bottle.picked_by != user_id:
        return jsonify({'message': '你没有权限操作此漂流瓶'}), 403
    
    if bottle.is_available:
        return jsonify({'message': '该漂流瓶未被打捞'}), 400
    
    if message_content:
        new_content = bottle.current_content + '\n\n--- ' + datetime.utcnow().strftime('%Y-%m-%d %H:%M') + ' ---\n' + message_content
        
        bottle.current_content = new_content
        
        bottle_message = BottleMessage(
            bottle_id=bottle_id,
            user_id=user_id,
            content=message_content
        )
        db.session.add(bottle_message)
    
    bottle.is_available = True
    bottle.picked_at = None
    bottle.picked_by = None
    
    db.session.commit()
    
    return jsonify({'message': '漂流瓶已扔回大海', 'success': True}), 200


@app.route('/api/start_conversation', methods=['POST'])
@jwt_required()
def start_conversation():
    current_user = get_jwt_identity()
    user_id = current_user['id']
    data = request.get_json()
    
    bottle_id = data.get('bottle_id')
    initial_message = data.get('message', '').strip()
    
    if not bottle_id:
        return jsonify({'message': '缺少漂流瓶ID'}), 400
    
    bottle = Bottle.query.get(bottle_id)
    if not bottle:
        return jsonify({'message': '漂流瓶不存在'}), 404
    
    if bottle.picked_by != user_id:
        return jsonify({'message': '你没有权限操作此漂流瓶'}), 403
    
    if bottle.is_available:
        return jsonify({'message': '该漂流瓶已被扔回'}), 400
    
    if bottle.conversation_id:
        existing_conv = Conversation.query.get(bottle.conversation_id)
        if existing_conv and (
            (existing_conv.sender_id == user_id and not existing_conv.is_deleted_by_sender) or
            (existing_conv.receiver_id == user_id and not existing_conv.is_deleted_by_receiver)
        ):
            return jsonify({
                'message': '对话已存在',
                'conversation_id': existing_conv.id,
                'success': True
            }), 200
    
    conversation = Conversation(
        bottle_id=bottle_id,
        sender_id=bottle.user_id,
        receiver_id=user_id
    )
    db.session.add(conversation)
    db.session.flush()
    
    bottle.conversation_id = conversation.id
    
    if initial_message:
        message = Message(
            conversation_id=conversation.id,
            sender_id=user_id,
            content=initial_message
        )
        db.session.add(message)
    
    db.session.commit()
    
    return jsonify({
        'message': '对话已创建',
        'conversation_id': conversation.id,
        'success': True
    }), 201


@app.route('/api/conversations', methods=['GET'])
@jwt_required()
def get_conversations():
    current_user = get_jwt_identity()
    user_id = current_user['id']
    
    conversations = Conversation.query.filter(
        db.or_(
            db.and_(Conversation.sender_id == user_id, Conversation.is_deleted_by_sender == False),
            db.and_(Conversation.receiver_id == user_id, Conversation.is_deleted_by_receiver == False)
        )
    ).order_by(Conversation.updated_at.desc()).all()
    
    result = []
    for conv in conversations:
        bottle = Bottle.query.get(conv.bottle_id)
        other_user_id = conv.receiver_id if conv.sender_id == user_id else conv.sender_id
        other_user = User.query.get(other_user_id)
        
        last_message = conv.messages.order_by(Message.created_at.desc()).first()
        
        result.append({
            'id': conv.id,
            'bottle_id': conv.bottle_id,
            'bottle_preview': bottle.original_content[:50] + '...' if bottle and len(bottle.original_content) > 50 else (bottle.original_content if bottle else ''),
            'other_user': {
                'id': other_user_id,
                'username': other_user.username if other_user else '未知用户'
            },
            'last_message': {
                'content': last_message.content[:50] + '...' if last_message and len(last_message.content) > 50 else (last_message.content if last_message else None),
                'created_at': last_message.created_at.strftime('%Y-%m-%d %H:%M') if last_message else None
            } if last_message else None,
            'created_at': conv.created_at.strftime('%Y-%m-%d %H:%M'),
            'updated_at': conv.updated_at.strftime('%Y-%m-%d %H:%M')
        })
    
    return jsonify({'conversations': result, 'success': True}), 200


@app.route('/api/conversations/<int:conversation_id>', methods=['GET'])
@jwt_required()
def get_conversation_detail(conversation_id):
    current_user = get_jwt_identity()
    user_id = current_user['id']
    
    conv = Conversation.query.get(conversation_id)
    if not conv:
        return jsonify({'message': '对话不存在', 'success': False}), 404
    
    if conv.sender_id != user_id and conv.receiver_id != user_id:
        return jsonify({'message': '没有权限查看此对话', 'success': False}), 403
    
    if (conv.sender_id == user_id and conv.is_deleted_by_sender) or (conv.receiver_id == user_id and conv.is_deleted_by_receiver):
        return jsonify({'message': '对话已被删除', 'success': False}), 404
    
    bottle = Bottle.query.get(conv.bottle_id)
    other_user_id = conv.receiver_id if conv.sender_id == user_id else conv.sender_id
    other_user = User.query.get(other_user_id)
    
    messages = []
    for msg in conv.messages:
        msg_sender = User.query.get(msg.sender_id)
        messages.append({
            'id': msg.id,
            'content': msg.content,
            'sender_id': msg.sender_id,
            'is_me': msg.sender_id == user_id,
            'username': msg_sender.username if msg_sender else '未知用户',
            'created_at': msg.created_at.strftime('%Y-%m-%d %H:%M')
        })
    
    return jsonify({
        'success': True,
        'conversation': {
            'id': conv.id,
            'bottle_id': conv.bottle_id,
            'bottle_content': bottle.original_content if bottle else '',
            'other_user': {
                'id': other_user_id,
                'username': other_user.username if other_user else '未知用户'
            },
            'messages': messages,
            'created_at': conv.created_at.strftime('%Y-%m-%d %H:%M')
        }
    }), 200


@app.route('/api/conversations/<int:conversation_id>/send', methods=['POST'])
@jwt_required()
def send_message(conversation_id):
    current_user = get_jwt_identity()
    user_id = current_user['id']
    data = request.get_json()
    
    content = data.get('content', '').strip()
    
    if not content:
        return jsonify({'message': '消息内容不能为空', 'success': False}), 400
    
    conv = Conversation.query.get(conversation_id)
    if not conv:
        return jsonify({'message': '对话不存在', 'success': False}), 404
    
    if conv.sender_id != user_id and conv.receiver_id != user_id:
        return jsonify({'message': '没有权限发送消息', 'success': False}), 403
    
    if (conv.sender_id == user_id and conv.is_deleted_by_sender) or (conv.receiver_id == user_id and conv.is_deleted_by_receiver):
        return jsonify({'message': '对话已被删除，无法发送消息', 'success': False}), 400
    
    message = Message(
        conversation_id=conversation_id,
        sender_id=user_id,
        content=content
    )
    db.session.add(message)
    db.session.commit()
    
    sender = User.query.get(user_id)
    
    return jsonify({
        'message': '消息发送成功',
        'success': True,
        'msg': {
            'id': message.id,
            'content': message.content,
            'sender_id': message.sender_id,
            'is_me': True,
            'username': sender.username if sender else '未知用户',
            'created_at': message.created_at.strftime('%Y-%m-%d %H:%M')
        }
    }), 201


@app.route('/api/conversations/<int:conversation_id>/delete', methods=['POST'])
@jwt_required()
def delete_conversation(conversation_id):
    current_user = get_jwt_identity()
    user_id = current_user['id']
    
    conv = Conversation.query.get(conversation_id)
    if not conv:
        return jsonify({'message': '对话不存在', 'success': False}), 404
    
    if conv.sender_id != user_id and conv.receiver_id != user_id:
        return jsonify({'message': '没有权限删除此对话', 'success': False}), 403
    
    if conv.sender_id == user_id:
        conv.is_deleted_by_sender = True
    else:
        conv.is_deleted_by_receiver = True
    
    db.session.commit()
    
    return jsonify({'message': '对话已删除', 'success': True}), 200


with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
