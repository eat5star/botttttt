# AI-Powered Healthcare Chatbot

A comprehensive healthcare chatbot system built with FastAPI backend and React frontend, featuring PDF document processing, vector search, and AI-powered responses.

## 🏗️ Architecture

### Backend (FastAPI)
- **PDF Processing**: Upload and extract text from healthcare documents
- **Vector Search**: ChromaDB for semantic document search using sentence transformers
- **AI Integration**: Gemini AI API for intelligent responses with fallback to document content
- **Session Management**: User session tracking and conversation history
- **Security**: Input validation, error handling, and secure API design

### Frontend (React + TypeScript)
- **Responsive Chat Interface**: Modern, mobile-friendly design with Tailwind CSS
- **File Upload**: Drag-and-drop PDF upload functionality
- **Real-time Chat**: Interactive messaging with typing indicators
- **Source Attribution**: Clear display of information sources and medical disclaimers
- **Session Persistence**: Maintains conversation context

## 🚀 Features

- ✅ **PDF Document Upload & Processing**
- ✅ **Semantic Search** through uploaded healthcare documents
- ✅ **AI-Powered Responses** with Gemini API integration
- ✅ **Fallback Responses** using document content when AI is unavailable
- ✅ **Session Management** with conversation history
- ✅ **Medical Disclaimers** and source attribution
- ✅ **Responsive Design** for desktop and mobile
- ✅ **Error Handling** and input validation
- ✅ **CORS Support** for cross-origin requests

## 🛠️ Technology Stack

### Backend
- **FastAPI** - Modern Python web framework
- **ChromaDB** - Vector database for semantic search
- **Sentence Transformers** - Text embedding models
- **Google Generative AI** - Gemini API integration
- **PyPDF2** - PDF text extraction
- **Uvicorn** - ASGI server

### Frontend
- **React 18** - Modern React with hooks
- **TypeScript** - Type-safe JavaScript
- **Tailwind CSS** - Utility-first CSS framework
- **Axios** - HTTP client for API communication
- **Lucide React** - Beautiful icons

## 📦 Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm or yarn

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   ```bash
   # Create .env file
   echo "GEMINI_API_KEY=your_gemini_api_key_here" > .env
   ```

4. **Start the backend server:**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 12000 --reload
   ```

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start the development server:**
   ```bash
   npm start
   ```

The application will be available at:
- **Backend API**: http://localhost:12000
- **Frontend**: http://localhost:3000

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```env
# Required for AI responses (optional - system works without it)
GEMINI_API_KEY=your_gemini_api_key_here

# Optional configurations
UPLOAD_DIR=./uploads
VECTOR_DB_DIR=./chroma_db
MAX_FILE_SIZE=10485760  # 10MB
```

### API Endpoints

#### Health Check
```
GET /health
```

#### Chat
```
POST /api/v1/chat
Content-Type: application/json

{
  "message": "What should I do for a common cold?",
  "age": 25,
  "session_id": "optional-session-id"
}
```

#### PDF Upload
```
POST /api/v1/upload/pdf
Content-Type: multipart/form-data

file: [PDF file]
```

## 🧪 Testing

### Backend Testing
```bash
cd backend

# Test health endpoint
curl http://localhost:12000/health

# Test chat endpoint
curl -X POST -H "Content-Type: application/json" \
  -d '{"message": "What are the symptoms of flu?", "age": 30}' \
  http://localhost:12000/api/v1/chat

# Test PDF upload
curl -X POST -F "file=@sample.pdf" \
  http://localhost:12000/api/v1/upload/pdf
```

### Frontend Testing
The frontend includes a health monitoring system that displays:
- Backend connectivity status
- Real-time connection monitoring
- Error handling and user feedback

## 🔒 Security Features

- **Input Validation**: All user inputs are validated and sanitized
- **File Type Validation**: Only PDF files are accepted for upload
- **Size Limits**: File upload size restrictions
- **Error Handling**: Graceful error handling without exposing sensitive information
- **CORS Configuration**: Secure cross-origin resource sharing
- **Session Security**: Secure session management and cleanup

## 📱 Usage

1. **Upload Healthcare Documents**: Use the file upload interface to add PDF documents containing healthcare information

2. **Ask Questions**: Type questions about health topics in the chat interface

3. **Get Informed Responses**: The system will:
   - Search uploaded documents for relevant information
   - Provide AI-enhanced responses when available
   - Fall back to document content when AI is unavailable
   - Always include medical disclaimers and source attribution

4. **View Sources**: All responses include source attribution showing which documents were used

## 🚨 Medical Disclaimer

**IMPORTANT**: This chatbot is designed for educational and informational purposes only. It should not be used as a substitute for professional medical advice, diagnosis, or treatment. Always consult with qualified healthcare professionals for medical concerns.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🔮 Future Enhancements

- [ ] Multi-language support
- [ ] Voice input/output capabilities
- [ ] Integration with medical databases
- [ ] Advanced analytics and reporting
- [ ] Mobile app development
- [ ] Integration with electronic health records (EHR)
- [ ] Advanced AI models for specialized medical domains

## 📞 Support

For support, please open an issue in the GitHub repository or contact the development team.

---

**Built with ❤️ for better healthcare accessibility**