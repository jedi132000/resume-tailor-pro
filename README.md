# 🎯 AI Resume Tailor

Intelligent resume tailoring using AI to customize resumes for specific job postings.

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- OpenAI API key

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

### Run Applications

**Option 1: Direct OpenAI Integration (Recommended)**
```bash
streamlit run resume_tailor_pro.py --server.port 8507
```

**Option 2: CrewAI Multi-Agent System**  
```bash
streamlit run streamlit_app_simple.py --server.port 8506
```

## 📋 Usage

1. Upload your resume (txt/md format)
2. Provide job description (URL or paste directly)
3. Click "Tailor Resume" to generate customized version
4. Download your job-specific resume

## 🛠️ Core Files

- `resume_tailor_pro.py` - Direct OpenAI integration app
- `streamlit_app_simple.py` - CrewAI multi-agent system  
- `direct_tailoring.py` - Core tailoring logic
- `interview_manager.py` - Interview practice features
- `config/` - AI agent configurations