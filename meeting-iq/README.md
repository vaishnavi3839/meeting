# MeetingIQ - AI-Powered Meeting Intelligence System

A comprehensive meeting analysis system that processes video/audio recordings to provide real-time insights on engagement, sentiment, speaker dynamics, and meeting efficiency.

## 🚀 Quick Start - Run on Localhost

### Method 1: Using Setup Scripts (Easiest)

**Windows:**
```bash
# Double-click run_dashboard.bat
# OR run in PowerShell:
.\run_dashboard.bat
```

**Mac/Linux:**
```bash
chmod +x run_dashboard.sh
./run_dashboard.sh
```

### Method 2: Manual Setup

**Step 1: Install Dependencies**
```bash
cd meeting-iq
python -m venv venv

# Windows:
venv\Scripts\activate

# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

**Step 2: Install spaCy Model**
```bash
python -m spacy download en_core_web_sm
```

**Step 3: Run Dashboard**
```bash
streamlit run app/main.py
```

**Step 4: Open Browser**
The dashboard will automatically open at: **http://localhost:8501**

## 📊 What You'll See

### Streamlit Dashboard (Main Interface)

1. **Main Page** (`app/main.py`): 
   - Overview with efficiency score
   - Engagement timeline
   - Sentiment analysis
   - Speaker distribution
   - Action items

2. **📊 Analysis Page**: Detailed charts and visualizations

3. **🎬 Live Monitor**: Real-time monitoring interface

4. **👥 Profiles**: Personality profiles and team insights

5. **🕸️ Network**: Interactive conversation network graph

6. **📧 Follow-up**: Action item tracking and email generation

### FastAPI Backend (Optional)

Run the API server separately:
```bash
# Windows:
.\run_api.bat

# Mac/Linux:
chmod +x run_api.sh
./run_api.sh
```

API will be available at: **http://localhost:8000**
API Documentation: **http://localhost:8000/docs**

## 🎯 Testing Without Video Files

The dashboard works in **demo mode** with sample data even without uploading files! You can:
- ✅ Navigate through all pages
- ✅ See sample visualizations
- ✅ Test all features
- ✅ Explore the interface

## 📁 Project Structure

```
meeting-iq/
├── app/                    # Streamlit dashboard
│   ├── main.py            # Main dashboard (START HERE)
│   └── pages/             # 5 sub-pages
├── api/                   # FastAPI backend
│   └── main.py
├── src/                   # Core modules
│   ├── cv_engine/        # Computer vision
│   ├── nlp_engine/       # NLP processing
│   ├── algorithms/       # Core algorithms
│   └── ...
├── requirements.txt       # Dependencies
├── run_dashboard.bat      # Windows setup script
└── run_dashboard.sh       # Mac/Linux setup script
```

## 🔧 Common Issues & Fixes

### Port Already in Use
```bash
# Change port for Streamlit
streamlit run app/main.py --server.port 8502
```

### Module Not Found
```bash
# Make sure virtual environment is activated
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

### dlib Installation Issues (Windows)
```bash
pip install cmake
pip install dlib
# Or skip dlib for now (not critical for basic functionality)
```

### pyannote.audio Needs Token
1. Create account at https://huggingface.co
2. Accept terms at https://huggingface.co/pyannote/speaker-diarization-3.1
3. Get token from https://huggingface.co/settings/tokens
4. Create `.env` file: `PYANNOTE_TOKEN=your_token_here`
   - Note: This is optional for basic functionality

## 📚 Features

- **📊 Engagement Analysis**: Real-time engagement scoring
- **🎭 Sentiment Analysis**: Track meeting sentiment
- **👥 Speaker Dynamics**: Analyze participation and influence
- **🕸️ Conversation Network**: Visualize interactions
- **📝 Action Items**: Automatic extraction
- **📧 Follow-up Automation**: Generate summaries and emails
- **⚡ Real-time Monitoring**: Live alerts and suggestions
- **🎭 Personality Profiling**: Speaker archetypes

## 🧪 Testing

```bash
# Run tests
pytest tests/

# Or specific test
pytest tests/test_cv_engine.py
```

## 📖 Documentation

- **SETUP.md**: Detailed setup instructions
- **API Documentation**: http://localhost:8000/docs (when API is running)
- Code is well-documented with docstrings

## 💡 Tips

1. **Start Simple**: First, just run the dashboard and explore the interface
2. **Demo Mode**: Works without video files - uses sample data
3. **Upload Later**: Try uploading a video/audio file after exploring
4. **Check Logs**: Terminal output shows what's happening
5. **API Optional**: Dashboard works standalone, API is for programmatic access

## 🆘 Need Help?

1. Check the terminal output for error messages
2. Ensure Python 3.8+ is installed: `python --version`
3. Verify virtual environment is activated
4. Check SETUP.md for detailed troubleshooting

## 📝 Next Steps After Running

1. ✅ Explore the main dashboard
2. ✅ Check out all 5 pages
3. ✅ Try uploading a test video/audio file
4. ✅ Review the API documentation
5. ✅ Read the code to understand how it works

---

**Ready to start?** Just run `streamlit run app/main.py` and open your browser! 🚀
