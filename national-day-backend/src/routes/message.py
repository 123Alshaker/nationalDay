from flask import Blueprint, request, jsonify
from src.models.message import Message, db

message_bp = Blueprint('message', __name__)

@message_bp.route('/messages', methods=['GET'])
def get_messages():
    try:
        messages = Message.query.order_by(Message.timestamp.desc()).all()
        return jsonify([message.to_dict() for message in messages])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@message_bp.route('/messages', methods=['POST'])
def create_message():
    try:
        data = request.get_json()
        
        if not data or 'content' not in data:
            return jsonify({'error': 'Content is required'}), 400
        
        content = data['content'].strip()
        if not content:
            return jsonify({'error': 'Content cannot be empty'}), 400
        
        if len(content) > 500:
            return jsonify({'error': 'Content too long (max 500 characters)'}), 400
        
        sender_name = data.get('sender_name', '').strip() if data.get('sender_name') else None
        
        message = Message(
            content=content,
            sender_name=sender_name
        )
        
        db.session.add(message)
        db.session.commit()
        
        return jsonify(message.to_dict()), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@message_bp.route('/messages/<int:message_id>', methods=['DELETE'])
def delete_message(message_id):
    try:
        message = Message.query.get_or_404(message_id)
        db.session.delete(message)
        db.session.commit()
        return jsonify({'message': 'Message deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@message_bp.route('/messages/count', methods=['GET'])
def get_message_count():
    try:
        count = Message.query.count()
        return jsonify({'count': count})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

