from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file, jsonify
from werkzeug.utils import secure_filename
from models import db, User, Book
from utils import extract_text
import os
from datetime import datetime
from openai import OpenAI
from gtts import gTTS
import io
from utils import translate_text


app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///books.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
app.config['ALLOWED_EXTENSIONS'] = {'pdf', 'epub', 'txt'}

db.init_app(app)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('static/audio', exist_ok=True)

def get_openai_client():
    api_key = os.environ.get('OPENAI_API_KEY')
    if not api_key:
        return None
    try:
        return OpenAI(api_key=api_key)
    except Exception as e:
        print(f"OpenAI client error: {e}")
        return None

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.before_request
def create_tables():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', password='1234')
        db.session.add(admin)
        db.session.commit()

@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('library'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username, password=password).first()
        
        if user:
            session['user_id'] = user.id
            session['username'] = user.username
            flash('Login successful!', 'success')
            return redirect(url_for('library'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('login'))

@app.route('/library')
def library():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    books = Book.query.filter_by(user_id=user_id).order_by(Book.upload_date.desc()).all()
    
    return render_template('library.html', books=books, username=session.get('username'))

@app.route('/upload', methods=['POST'])
def upload_book():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    if 'book' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['book']
    
    if not file.filename or file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Only PDF, EPUB, and TXT files are allowed'}), 400
    
    filename = secure_filename(file.filename)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    unique_filename = f"{timestamp}_{filename}"
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
    
    file.save(file_path)
    
    file_type = filename.rsplit('.', 1)[1].lower()
    content = extract_text(file_path, file_type)
    
    book = Book(
        title=filename,
        filename=unique_filename,
        file_path=file_path,
        file_type=file_type,
        content=content[:50000] if content else '',
        user_id=session['user_id']
    )
    
    db.session.add(book)
    db.session.commit()
    
    flash(f'Book "{filename}" uploaded successfully!', 'success')
    return jsonify({'success': True, 'message': 'Book uploaded successfully'})

@app.route('/translate', methods=['POST'])
def translate():
    text = request.form.get("text")
    target_lang = request.form.get("language")

    if not text or not target_lang:
        return jsonify({"error": "Missing text or language"}), 400

    try:
        translated = translate_text(text, target_lang)
        return jsonify({"translated_text": translated})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/download/<int:book_id>')
def download_book(book_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    book = Book.query.filter_by(id=book_id, user_id=session['user_id']).first()
    
    if not book:
        flash('Book not found', 'error')
        return redirect(url_for('library'))
    
    return send_file(book.file_path, as_attachment=True, download_name=book.title)

@app.route('/delete/<int:book_id>', methods=['POST'])
def delete_book(book_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    book = Book.query.filter_by(id=book_id, user_id=session['user_id']).first()
    
    if not book:
        return jsonify({'error': 'Book not found'}), 404
    
    try:
        if os.path.exists(book.file_path):
            os.remove(book.file_path)
        
        db.session.delete(book)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Book deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/chat/<int:book_id>')
def chat(book_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    book = Book.query.filter_by(id=book_id, user_id=session['user_id']).first()
    
    if not book:
        flash('Book not found', 'error')
        return redirect(url_for('library'))
    
    return render_template('chat.html', book=book, username=session.get('username'))

@app.route('/api/chat', methods=['POST'])
def api_chat():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    data = request.json
    if not data:
        return jsonify({'error': 'Invalid request'}), 400
    
    book_id = data.get('book_id')
    message = data.get('message')
    language = data.get('language', 'English')
    
    if not book_id or not message:
        return jsonify({'error': 'Missing required fields'}), 400
    
    book = Book.query.filter_by(id=book_id, user_id=session['user_id']).first()
    
    if not book:
        return jsonify({'error': 'Book not found'}), 404
    
    try:
        client = get_openai_client()
        if not client:
            return jsonify({'error': 'OpenAI API key not configured. Please contact the administrator.'}), 500
        
        book_context = book.content[:4000] if book.content else "No content available"
        
        language_instructions = {
            'English': 'Respond in English.',
            'Hindi': 'Respond in Hindi (Devanagari script).',
            'Tamil': 'Respond in Tamil (Tamil script).'
        }
        
        lang_instruction = language_instructions.get(language, 'Respond in English.')
        
        system_message = f"""You are a helpful reading assistant. You help users understand and discuss the book they're reading.
Book title: {book.title}
{lang_instruction}

Here's an excerpt from the book:
{book_context}

Answer the user's questions about this book. Be helpful, informative, and friendly."""
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": message}
            ],
            max_tokens=500,
            temperature=0.7
        )
        
        ai_response = response.choices[0].message.content
        
        return jsonify({
            'success': True,
            'response': ai_response
        })
    
    except Exception as e:
        return jsonify({'error': f'AI error: {str(e)}'}), 500

@app.route('/api/tts', methods=['POST'])
def api_tts():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    data = request.json
    if not data:
        return jsonify({'error': 'Invalid request'}), 400
    
    text = data.get('text')
    language = data.get('language', 'English')
    
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    
    try:
        language_codes = {
            'English': 'en',
            'Hindi': 'hi',
            'Tamil': 'ta'
        }
        
        lang_code = language_codes.get(language, 'en')
        
        tts = gTTS(text=text, lang=lang_code, slow=False)
        
        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)
        
        return send_file(
            audio_buffer,
            mimetype='audio/mpeg',
            as_attachment=False,
            download_name='speech.mp3'
        )
    
    except Exception as e:
        return jsonify({'error': f'TTS error: {str(e)}'}), 500

@app.route('/read/<int:book_id>')
def read_book(book_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    book = Book.query.filter_by(id=book_id, user_id=session['user_id']).first()
    
    if not book:
        flash('Book not found', 'error')
        return redirect(url_for('library'))
    
    return render_template('read.html', book=book, username=session.get('username'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
