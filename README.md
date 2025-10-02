# 🎯 Resume Tailor Pro

A powerful AI-driven application that helps job seekers tailor t## 📁 Project Structure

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

### 📋 Sample Question Database

The included `interview_questions.json` provides:

- **100+ Questions** across 6 major categories
- **Difficulty Levels**: Easy, Medium, Hard
- **Question Types**: Behavioral, Technical, Situational
- **Professional Categories**:
  - General Interview Questions (8 questions)
  - Technical Questions (15 questions)
  - Leadership & Management (12 questions)  
  - Customer Service (10 questions)
  - Sales & Business Development (10 questions)
  - Problem-Solving & Critical Thinking (8 questions)

**Note**: The app works with or without this file - it includes fallback default questions. practice interview skills with real-time feedback and scoring.

## 🌟 Features

### Resume Tailoring
- **Multi-format Support**: Upload resumes in PDF, DOCX, TXT, or MD format
- **AI-Powered Tailoring**: Uses OpenAI GPT-4 or CrewAI for intelligent resume optimization
- **Job Board Integration**: Direct job posting analysis from LinkedIn, Indeed, and Glassdoor
- **Smart Analysis**: Extracts key requirements and tailors resume content accordingly

### Interview Practice System ⭐ NEW!
- **Comprehensive Question Database**: 100+ categorized interview questions
  - General Interview Questions
  - Technical Questions  
  - Leadership & Management
  - Customer Service
  - Sales & Business Development
  - Problem-Solving & Critical Thinking
- **AI-Powered Feedback**: Real-time scoring (1-5 scale) with detailed analysis
- **STAR Method Analysis**: Evaluates responses using Situation, Task, Action, Result framework
- **Session Management**: Persistent interview sessions with progress tracking
- **Performance Analytics**: Track improvement over time with detailed metrics

### Job Board Authentication
- **LinkedIn Integration**: Secure authentication and job posting analysis
- **Indeed Support**: Direct job URL processing and requirement extraction
- **Glassdoor Compatibility**: Company and role analysis capabilities

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- OpenAI API key
- Chrome browser (for job board authentication)

### Installation
```bash
# Clone and setup
git clone <repository-url>
cd taylor_job
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure API key
echo "OPENAI_API_KEY=your_api_key_here" > .env
```

### Launch Application
```bash
streamlit run app.py
```

The app will be available at `http://localhost:8501`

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

### Interview Practice ⭐ NEW!

1. **Navigate to Interview Practice Tab**
2. **Select Question Category**: Choose from built-in categories or use custom questions
3. **Answer Questions**: Type your responses in the text area
4. **Submit for AI Feedback**:
   - Instant scoring (1-5 scale)
   - Detailed strengths analysis
   - Areas for improvement
   - STAR method evaluation
   - Actionable suggestions

5. **Track Progress**: Review session history and analytics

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

### Version 3.0 - Consolidated Single File ⭐ LATEST!
- ✅ **Simplified Architecture**: Everything in one `app.py` file
- ✅ **Easy Deployment**: No complex module dependencies
- ✅ **Complete Interview System**: AI feedback, scoring, session persistence
- ✅ **Resume Tailoring**: OpenAI-powered with job content validation
- ✅ **File Support**: PDF, DOCX, TXT formats
- ✅ **Web Scraping**: URL-based job content fetching
- ✅ **Clean Codebase**: Consolidated for better maintainability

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