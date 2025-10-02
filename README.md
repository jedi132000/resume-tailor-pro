# 🎯 Resume Tailor Pro

A powerful AI-driven application that helps job seekers tailor their resumes and practice interview ski## 📂 Consolidated Architecture

```
taylor_job/
├── app.py                      # Complete application (single file)
├── interview_questions.json    # Optional question database
├── interview_sessions/         # Session persistence directory
├── requirements.txt           # Python dependencies
├── .env                       # Environment variables (create this)
└── README.md                  # This documentation
```

**All-in-One Design**: The entire application is consolidated into a single `app.py` file containing:
- Resume tailoring with OpenAI GPT-4
- Speech-enabled interview practice system
- Name extraction and auto-population
- AI feedback with context awareness
- Session management and analytics
- Complete UI/UX with professional designme feedback and scoring.

## 📁 Project Structure

```
taylor_job/
├── app.py                      # Complete application (all-in-one)
├── interview_questions.json    # Question database (optional)
├── interview_sessions/         # Session persistence directory
├── requirements.txt           # Python dependencies  
├── .env                       # Environment variables (create this)
└── README.md                  # This file
```

**Simple Structure:** Everything is contained in a single `app.py` file for easy deployment and management.

## 🌟 Features

### Resume Tailoring
- **Multi-format Support**: Upload resumes in PDF, DOCX, TXT, or MD format
- **AI-Powered Tailoring**: Uses OpenAI GPT-4 or CrewAI for intelligent resume optimization
- **Job Board Integration**: Direct job posting analysis from LinkedIn, Indeed, and Glassdoor
- **Smart Analysis**: Extracts key requirements and tailors resume content accordingly

### 🎤 Speech-Enabled Interview Practice System
- **🎤 Speech-to-Text Integration**: Practice interviews by speaking naturally using your microphone
- **🎯 Personalized AI Questions**: Custom questions generated from your tailored resume and job description
- **Name Auto-Population**: Automatically extracts and populates your name from uploaded resumes
- **AI-Powered Feedback**: Context-aware scoring (1-5 scale) that references your background
- **STAR Method Analysis**: Evaluates responses using Situation, Task, Action, Result framework
- **🎤 Speech Quality Analysis**: Analyzes pace, filler words, professional language, and confidence
- **Transcript Editing**: Speak first, then edit the transcript for perfect responses
- **Session Management**: Persistent interview sessions with comprehensive analytics
- **Performance Tracking**: Monitor improvement with speech metrics and gamified progress

### Job Board Authentication
- **LinkedIn Integration**: Secure authentication and job posting analysis
- **Indeed Support**: Direct job URL processing and requirement extraction
- **Glassdoor Compatibility**: Company and role analysis capabilities

## 🚀 Quick Start

### Prerequisites
- **Python 3.8+** (Tested on Python 3.13)
- **OpenAI API key** (for AI features)
- **Virtual environment** (recommended)
- **For Speech Features**: Microphone access and system audio dependencies

### Installation
```bash
# Clone and setup
git clone <repository-url>
cd taylor_job
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install core dependencies
pip install -r requirements.txt

# Install speech recognition dependencies (macOS)
brew install portaudio  # Required for PyAudio
pip install pyaudio SpeechRecognition

# Configure API key
echo "OPENAI_API_KEY=your_api_key_here" > .env
```

### Launch Application
```bash
# Activate virtual environment and run
source venv/bin/activate
streamlit run app.py --server.port 8509
```

The app will be available at `http://localhost:8509`

### 🧪 Quick Test

1. **Resume Tailoring**: Upload a sample resume and paste a job description to see AI tailoring
2. **Interview Practice**: Try the "General Interview Questions" category - answer "Tell me about yourself" to get AI feedback with scoring
3. **Custom Questions**: Modify `interview_questions.json` to add your own questions

## 🎯 Usage Guide

### Resume Tailoring

1. **Navigate to Resume Tailoring Tab**
2. **Choose Your AI Engine**:
   - **OpenAI GPT-4**: Premium quality, requires API key
   - **CrewAI**: Alternative AI engine with specialized agents

3. **Upload Your Resume**: Support for PDF, DOCX, TXT, MD formats

4. **Add Job Information**:
   - Paste job posting text directly, OR
   - Enter job board URLs (LinkedIn, Indeed, Glassdoor)

5. **Get Tailored Resume**: AI analyzes requirements and optimizes your resume

### Interview Practice 🎤 SPEECH-ENABLED!

1. **Navigate to Interview Practice Tab**
2. **Select Question Category**: Choose from built-in categories or **🎯 Personalized Interview** (if you've tailored a resume)
3. **Choose Input Method**: 
   - **🎤 Speak your answer**: Most realistic practice using voice
   - **✍️ Type your answer**: Traditional text input  
   - **🔄 Both**: Speak first, then edit transcript
4. **AI Analysis**: Get comprehensive feedback including:
   - Instant scoring (1-5 scale)
   - Detailed strengths analysis
   - Areas for improvement
   - STAR method evaluation
   - **🎤 Speech quality analysis** (pace, filler words, confidence)
   - Personalized suggestions

5. **Track Progress**: Review session history and analytics with speech metrics

#### 📝 Custom Question Database

The app includes a sample `interview_questions.json` file with 100+ categorized questions. You can:

- **Use Built-in Questions**: The app works without the JSON file using default questions
- **Customize Questions**: Modify `interview_questions.json` to add your own questions
- **Create Categories**: Add new question categories for specialized roles

## � Project Structure

```
taylor_job/
├── app.py                      # Main Streamlit application
├── interview_manager.py        # Interview practice core logic
├── interview_analytics.py      # Performance tracking and analytics
├── interview_questions.json    # Question database
├── direct_tailoring.py         # OpenAI-based resume tailoring
├── crewai_tailoring.py        # CrewAI-based resume tailoring
├── job_auth.py                # Job board authentication
├── interview_sessions/         # Session persistence directory
├── requirements.txt           # Python dependencies
├── .env                       # Environment variables (create this)
└── README.md                  # This file
```

## 🔧 Configuration

### AI Engine Setup
- **OpenAI GPT-4**: Set `OPENAI_API_KEY` in `.env` file for all AI features

### Interview Question Customization

The app includes a sample `interview_questions.json` with the following structure:

```json
{
  "categories": [
    {
      "name": "General Interview Questions",
      "description": "Common questions asked in most interviews",
      "questions": [
        {
          "id": "gen_001",
          "question": "Tell me about yourself.",
          "difficulty": "Easy",
          "type": "behavioral"
        }
      ]
    }
  ]
}
```

#### 🎯 How to Generate Custom Questions

1. **Use the Sample**: The included `interview_questions.json` has 100+ questions across categories:
   - General Interview Questions
   - Technical Questions
   - Leadership & Management
   - Customer Service
   - Sales & Business Development
   - Problem-Solving & Critical Thinking

2. **Add Your Own Categories**:
   ```json
   {
     "name": "Your Custom Category",
     "description": "Description of your category",
     "questions": [...]
   }
   ```

3. **Create Role-Specific Questions**:
   - Software Engineering
   - Data Science
   - Marketing
   - Project Management
   - Healthcare
   - Finance

4. **Question Properties**:
   - `id`: Unique identifier
   - `question`: The interview question text
   - `difficulty`: "Easy", "Medium", or "Hard"
   - `type`: "behavioral", "technical", "situational"

#### 🚀 Using Without Custom Questions
The app works perfectly without the JSON file using built-in default questions!

## 🐛 Troubleshooting

### Common Issues

1. **"OpenAI API Error"**
   - Verify your API key in `.env` file
   - Check API key permissions and quota
   - Try switching to CrewAI engine

2. **"Port already in use"**
   ```bash
   pkill -f streamlit
   streamlit run app.py --server.port 8502
   ```

3. **Interview feedback not appearing**
   - Check browser console for errors
   - Verify session persistence in `interview_sessions/` directory
   - Review debug output in terminal

4. **File upload issues**
   - Ensure file format is supported (PDF, DOCX, TXT, MD)
   - Check file size limits
   - Verify file is not corrupted

### Debug Mode
Enable enhanced debugging by checking terminal output while using the application.

## 🔮 Recent Updates

### Version 4.0 - Speech-Enabled Interview Practice ⭐ LATEST!
- ✅ **🎤 Speech-to-Text Integration**: Full voice-enabled interview practice
- ✅ **🎯 Personalized AI Questions**: Custom questions from resume + job description
- ✅ **Name Auto-Population**: Seamless name extraction from resumes
- ✅ **Context-Aware AI Feedback**: References your specific background and experience  
- ✅ **Speech Quality Analysis**: Comprehensive verbal communication assessment
- ✅ **Enhanced UI/UX**: Professional gradient design with gamification
- ✅ **Complete Consolidation**: Everything in single `app.py` file
- ✅ **Robust Dependencies**: Full speech recognition stack with error handling

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- OpenAI for GPT-4 API
- CrewAI for alternative AI engine
- Streamlit for the web framework
- The job seeker community for feedback and requirements

## 📞 Support

For support, issues, or feature requests:
- Create an issue in the GitHub repository
- Check the troubleshooting section above
- Review debug output in terminal for technical issues

---

**Built with ❤️ for job seekers everywhere**
- **Data Protection**: No resume data transmitted except to OpenAI API

## 📈 Performance Optimization

- **Quality Scoring**: Content assessment prevents wasted API calls
- **Intelligent Caching**: Session management reduces authentication overhead
- **Error Recovery**: Smart retry logic minimizes failed processing
- **Resource Management**: Efficient WebDriver lifecycle management

## 🎯 Best Practices

1. **Job Description Quality**: Use complete, detailed job postings for best results
2. **Aggressiveness Level**: Start with level 6-7, adjust based on results
3. **Authentication**: Use interactive login for reliable job board access
4. **Content Review**: Always review AI-generated content before use
5. **Regular Updates**: Keep dependencies updated for security and performance