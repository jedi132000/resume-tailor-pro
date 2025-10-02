# 🎯 AI Resume Tailor Pro

Intelligent resume tailoring system with advanced job board authentication, multi-format file support, and aggressive AI customization for maximum job relevance.

## ✨ Key Features

- **🔒 Job Board Authentication**: Direct login to LinkedIn, Indeed, and Glassdoor for protected job postings
- **📁 Multi-Format Support**: Upload resumes in PDF, DOCX, TXT, or Markdown formats
- **🎯 Aggressive Tailoring**: Advanced AI system with 10-level customization intensity
- **🔍 Content Quality Detection**: Real-time job description quality assessment with scoring
- **🛡️ Smart Error Handling**: Intelligent detection of generic AI responses with retry logic
- **🔗 URL Auto-Conversion**: Automatic conversion of LinkedIn collection URLs to direct job links
- **📊 Real-Time Feedback**: Live content quality indicators and processing status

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

## 📋 How to Use

### 1. Upload Your Resume
- Supports **PDF, DOCX, TXT, and Markdown** files
- Automatic text extraction and formatting
- Preview extracted content before processing

### 2. Get Job Description
**Option A: Job Board Authentication**
- Click "Login to Job Boards" 
- Choose LinkedIn, Indeed, or Glassdoor
- Interactive login with session management
- Fetch protected job postings directly

**Option B: URL Fetching**
- Paste job URL (automatic LinkedIn format conversion)
- Real-time content quality assessment
- Quality score and improvement suggestions

**Option C: Manual Input**
- Paste job description directly
- Instant content quality validation

### 3. Customize Tailoring
- **Aggressiveness Level**: 1-10 scale for customization intensity
- **Content Quality Check**: Ensure high-quality job descriptions
- **Smart Retry Logic**: Automatic handling of generic AI responses

### 4. Generate & Download
- AI-powered resume customization
- Job-specific keyword optimization
- Download tailored resume in original format

## 🛠️ Core Architecture

- `app.py` - Main application with enhanced UI and job board integration
- `job_auth.py` - Complete authentication system for job boards
- `direct_tailoring.py` - Advanced AI tailoring engine with quality controls
- `interview_manager.py` - Interview practice and analytics features
- `utils.py` - Utility functions and helpers

## 🔧 Technical Features

### Job Board Authentication
- **Selenium WebDriver**: Chrome-based automation with anti-detection measures
- **Session Management**: Persistent login sessions with individual logout capabilities  
- **Interactive Login**: Manual login flow for maximum reliability
- **Multi-Platform Support**: LinkedIn, Indeed, Glassdoor integration

### AI Tailoring Engine
- **Direct OpenAI Integration**: GPT-4 powered with dynamic parameter control
- **Aggressiveness Scaling**: 1-10 intensity levels for customization depth
- **Content Quality Validation**: Real-time assessment with scoring algorithm
- **Generic Response Detection**: Intelligent retry logic for poor AI outputs
- **Keyword Optimization**: Advanced job-specific terminology matching

### File Processing
- **Multi-Format Support**: PDF (PyPDF2), DOCX (python-docx), TXT, Markdown
- **Text Extraction**: Automatic formatting preservation and cleanup
- **Content Preview**: Extracted text validation before processing

### URL Processing
- **Auto-Conversion**: LinkedIn collections URLs to direct job view format
- **Content Scraping**: BeautifulSoup4 with quality assessment
- **Error Handling**: Comprehensive validation and user feedback

## 🚨 Troubleshooting

### Job Fetching Issues
- **URL Format**: Ensure LinkedIn URLs are direct job links, not collection URLs
- **Authentication**: Use interactive login if automatic auth fails
- **Content Quality**: Check quality score - aim for 70+ for best results

### AI Response Problems
- **Generic Responses**: System auto-detects and retries with enhanced prompts
- **Low Quality Input**: Improve job description quality for better AI output
- **API Limits**: Check OpenAI API usage and rate limits

### File Upload Issues
- **Supported Formats**: PDF, DOCX, TXT, MD only
- **File Size**: Keep resumes under 10MB for optimal processing
- **Text Extraction**: Preview extracted text before tailoring

## 🔒 Security & Privacy

- **Local Processing**: All resume data processed locally
- **Secure Authentication**: No credential storage, session-based login
- **API Security**: OpenAI API key stored in secure .env file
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