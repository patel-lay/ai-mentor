# AI Mentor

A professional interview practice platform with AI-powered feedback for behavioral interviews.

## 🏗️ Project Structure

```
ai-mentor/
├── src/                          # Source code
│   ├── api/                       # Flask API endpoints
│   │   └── app.py               # Main Flask application
│   ├── evaluators/               # AI evaluation modules
│   │   └── ai_evaluator.py     # Ollama-based AI evaluator
│   ├── models/                   # Data models
│   │   └── question.py         # Question data model
│   ├── services/                 # Business logic
│   │   └── question_service.py  # Question management service
│   └── config.py               # Configuration settings
├── templates/                    # HTML templates
│   └── index.html              # Frontend interface
├── data/                        # Data files
│   └── questions.json           # Interview questions
├── uploads/                     # User uploaded files
├── tests/                       # Test files
│   └── test_ai_evaluator.py    # AI evaluator tests
├── main.py                      # Application entry point
├── requirements.txt              # Python dependencies
└── README.md                    # This file
```

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8+**
2. **FFmpeg** (for audio processing):
   ```bash
   # macOS
   brew install ffmpeg
   
   # Ubuntu/Debian
   sudo apt-get install ffmpeg
   ```

3. **Ollama** (for local AI evaluation):
   ```bash
   curl -fsSL https://ollama.ai/install.sh | sh
   ollama pull llama3.2
   ```

### Installation

1. **Clone and setup**:
   ```bash
   cd ai-mentor
   pip install -r requirements.txt
   ```

2. **Run the application**:
   ```bash
   python main.py
   ```

3. **Access the application**:
   Open `http://localhost:8000` in your browser

## 📋 Features

- **🎤 Audio Recording**: Record answers directly in the browser
- **🧠 AI Transcription**: Whisper-based speech-to-text
- **🤖 AI Evaluation**: Local Ollama model for interview feedback
- **📊 Structured Feedback**: Scores, strengths, weaknesses, and suggestions
- **🔄 Question Management**: Track used questions and progress
- **📱 Responsive UI**: Modern, mobile-friendly interface

## 🔧 Configuration

### Environment Variables

Create a `.env` file for configuration:
```env
SECRET_KEY=your-secret-key
FLASK_ENV=development
```

### AI Model Configuration

Edit `src/evaluators/ai_evaluator.py` to change the Ollama model:
```python
evaluator = AIEvaluator(model_name="llama3.2")  # or "mistral", "codellama", etc.
```

## 📝 API Endpoints

### GET `/question/next`
Returns the next unused interview question.

**Response:**
```json
{
  "message": "AI Mentor API is running",
  "status": "active",
  "question": {
    "id": "q001",
    "category": "leadership",
    "question": "Tell me about a time...",
    "difficulty": "medium"
  }
}
```

### POST `/answer`
Processes audio answer and returns AI evaluation.

**Request:**
- Content-Type: `multipart/form-data`
- Fields:
  - `audio_file`: Audio file (wav, mp3, flac, m4a, ogg)
  - `question_id`: Question identifier
  - `question_text`: Full question text
  - `question_category`: Question category

**Response:**
```json
{
  "message": "File uploaded and processed successfully",
  "transcription": "User's transcribed answer",
  "evaluation": {
    "scores": {
      "clarity": 8,
      "relevance": 7,
      "specificity": 6,
      "structure": 5,
      "overall": 7
    },
    "strengths": ["Provided specific examples"],
    "weaknesses": ["Could include more metrics"],
    "suggestions": ["Use STAR method consistently"]
  }
}
```

## 🧪 Testing

Run the test suite:
```bash
python tests/test_ai_evaluator.py
```

## 🔒 Security

- File upload validation and sanitization
- Content type verification
- File size limits (16MB)
- Secure filename handling

## 📈 Performance

- Local AI processing (no external API calls)
- Efficient audio processing with Whisper
- Optimized file handling
- Minimal dependencies

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Troubleshooting

### Common Issues

1. **FFmpeg not found**: Install FFmpeg and ensure it's in your PATH
2. **Ollama connection failed**: Ensure Ollama is running and the model is pulled
3. **File upload errors**: Check file format and size limits
4. **Audio transcription issues**: Ensure audio quality is sufficient

### Debug Mode

Enable debug mode by setting `FLASK_ENV=development` in your environment.

## 📞 Support

For issues and questions:
- Check the troubleshooting section
- Review the test files for usage examples
- Examine the logs for detailed error information
