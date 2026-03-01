from cards import *
from flask import Blueprint, render_template, redirect, url_for, flash, request, send_from_directory
from flask_login import login_required, current_user
from .models import User, Topic, Card
from . import db
from datetime import datetime, timedelta
from sqlalchemy import or_, and_
import re


study = Blueprint('study', __name__)

@study.route('/')
def index():
    if not current_user.is_authenticated:
        return redirect(url_for('auth.login_page'))

    topics = Topic.query.filter_by(user_id=current_user.id).all()
    return render_template('index.html', topics=topics)

@study.route('/create_topic', methods=['GET','POST'])
@login_required
def create_topic():
    if request.method == 'POST':
        try:
            title = request.form.get('topicTitle','empty')
            description = request.form.get('topicDescription')
            category = request.form.get('topicCategory')
            difficulty = request.form.get('topicDifficulty')
            question = request.form.get('card-question') 
            answer = request.form.get('card-answer')
            print(title,description, category, difficulty)
        
            new_topic = Topic(title=title, description=description,category=category, 
                            difficulty=difficulty, user_id = current_user.id )
            db.session.add(new_topic)
            db.session.flush()

            new_card = Card(topic_id=new_topic.id, question = question, answer=answer)
            db.session.add(new_card)

            db.session.commit()

            flash('Topic and card created successfully!', 'success')
            return redirect(url_for('study.review_topic'))
        
        except Exception as e:
            print(f'error : {e}')
            flash(f'An error has occurred!', 'danger')      
    return render_template('decks.html')

@study.route('/review', methods=['GET', 'POST'])
@login_required
def review_topic():
    if request.method == 'POST':
        topic_to_delete = request.form.get('topic_delete')

        if topic_to_delete:
            try:
                selected_topic = Topic.query.filter_by(id = topic_to_delete, user_id=current_user.id).first()
                if selected_topic:
                    selected_topic.delete_topic()
                    flash('topic deleted from group', 'success')
            except Exception as e:
                flash('an error occurred!', 'danger')
                print(f'error: {e}')
            return redirect(url_for('study.review_topic'))
            
    if request.method == 'GET':   
        try:
            topics_data = {level: Topic.query.filter_by(
                    user_id =current_user.id,
                    difficulty = level 
                ).all()
                for level in ['beginner', 'intermediate', 'advanced']
            }

            cards_data = Card.query.join(Topic).filter(
                Topic.user_id == current_user.id
            ).all()

        except Exception as e:
            print(f'error: {e}')
            flash('an error occurred!', 'danger')
        return  render_template('review.html', topics_data=topics_data, cards_data=cards_data)

@study.route('/chat', methods=['GET','POST'])
@login_required
def chat_AI():
    return render_template('includes/chat.html')