from flask import Flask, request, jsonify, send_from_directory, render_template
from werkzeug.utils import secure_filename
import os
import whisper
import json
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from evaluators.behavioral_agent import BehavioralAgent
from evaluators.coding_agent import CodingAgent
import ffmpeg

# Get project root directory
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

app = Flask(__name__, template_folder=os.path.join(PROJECT_ROOT, 'templates'))

# Configure upload settings
UPLOAD_FOLDER = os.path.join(PROJECT_ROOT, 'uploads')
ALLOWED_EXTENSIONS = {'wav', 'mp3', 'flac', 'm4a', 'ogg'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size


# Create uploads directory if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize Behavioral Agent
behavioral_agent = BehavioralAgent()

# Initialize Coding Agent
coding_agent = CodingAgent()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def serve_index():
    """Serve the main landing page"""
    return render_template('index.html')

@app.route('/behavioral')
def serve_behavioral():
    """Serve the behavioral interview practice page"""
    return render_template('behavioral.html')

@app.route('/dsa')
def serve_dsa():
    """Serve the DSA interview page"""
    return render_template('dsa.html')

@app.route('/api/dsa', methods=['POST'])
def dsa_message():
    """POST endpoint for DSA interview messages"""
    data = request.get_json()
    
    if not data or 'message' not in data:
        return jsonify({'error': 'Message is required'}), 400
    
    user_message = data['message']
    action = data.get('action', 'answer')  # 'start' or 'answer'
    topic = data.get('topic', 'general')
    
    try:
        if action == 'start':
            # Start a new interview session
            result = coding_agent.start_interview(topic)
            return jsonify({
                'response': result.get('question', result.get('response', '')),
                'status': result.get('status', 'success')
            })
        else:
            # Process the candidate's answer
            result = coding_agent.process_answer(user_message)
            
            return jsonify({
                'response': result.get('response', ''),
                'status': result.get('status', 'success')
            })
            
    except Exception as e:
        return jsonify({
            'error': str(e),
            'response': 'I encountered an error. Please try again.',
            'status': 'error'
        }), 500

@app.route('/question/next', methods=['GET'])
def get_text():
    """GET endpoint that returns a text response.
    Currently, it returns the first question in the json file.
    Later agent will choose the next question based on the roadmap"""
    #read questions.json and return the next question
    #rather than deleting a question from the json file, add a "used" field to the question and update the json file    
    with open(os.path.join(PROJECT_ROOT, 'data', 'questions.json')) as f:
        questions = json.load(f)
        #use the next question that has not been used
        question = None
        for q in questions['questions']:
            if not q.get('used', False):
                q['used'] = True
                question = q
                break
        #should it be json.dumps(questions, f) or json.dump(questions, f)?
        with open(os.path.join(PROJECT_ROOT, 'data', 'questions.json'), 'w') as f:
            json.dump(questions, f, indent=4)

    return jsonify({
        'message': 'AI Mentor API is running',
        'status': 'active',
        'description': 'API for processing audio files and questions',
        'question': question
    })

@app.route('/answer', methods=['POST'])
def process_answer():
    """POST endpoint that processes multipart/form-data with audio_file and question_id"""
    # Check if the post request has the file part
    if 'audio_file' not in request.files:
        return jsonify({'error': 'No audio_file part in the request'}), 400
    
    file = request.files['audio_file']
    
    # Check if question_id is provided
    if 'question_id' not in request.form:
        return jsonify({'error': 'question_id is required'}), 400
    
    # Check if question_text is provided
    if 'question_text' not in request.form:
        return jsonify({'error': 'question_text is required'}), 400
    
    # Check if question_category is provided
    if 'question_category' not in request.form:
        return jsonify({'error': 'question_category is required'}), 400
    
    question_id = request.form['question_id']
    question_text = request.form['question_text']
    question_category = request.form['question_category']
    
    # Check if file is selected
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Check file extension
    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed'}), 400
    
    # Save the file
    filename = secure_filename(file.filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(file_path)
    
    # Process the answer (placeholder for actual processing logic)
    # TODO: Add your audio processing and question answering logic here
    #use whisper to transcribe the audio file
    try:
        model = whisper.load_model("base")
        result = model.transcribe(file_path,fp16=False)
        transcription = result['text']
        
        # Evaluate the transcription using behavioral agent
        evaluation = behavioral_agent.evaluate_answer(question_text, transcription, question_category)
        
    except Exception as e:
        return jsonify({
            'error': f'Audio processing failed: {str(e)}. Please ensure FFmpeg is installed.',
            'message': 'Install FFmpeg with: brew install ffmpeg'
        }), 500
    
    return jsonify({
        'message': 'File uploaded and processed successfully',
        'question_id': question_id,
        'filename': filename,
        'file_path': file_path,
        'transcription': transcription,
        'evaluation': evaluation,
        'status': 'processed'
    })
def process_answer_test():
    #for testing purposes just use the preprocessed audio file and return it in text format
    file_path = 'uploads/recording.wav'
    question_text = """Tell me about a time when you had to lead a team through a challenging project. 
                       How did you motivate your team and what was the outcome?"""
    question_category = "leadership"
    # Process the answer (placeholder for actual processing logic)
    # TODO: Add your audio processing and question answering logic here
    #use whisper to transcribe the audio file
    try:
        model = whisper.load_model("base")
        result = model.transcribe(file_path, fp16=False)
        transcription = result['text']

        # Evaluate the transcription using behavioral agent
        evaluation = behavioral_agent.evaluate_answer(question_text, transcription, question_category)
    except Exception as e:
        print(f'Audio processing failed: {str(e)}. Please ensure FFmpeg is installed.')
        return
    return print(evaluation)
    

if __name__ == '__main__':
    process_answer_test()
    # app.run(debug=True, host='0.0.0.0', port=8000)
