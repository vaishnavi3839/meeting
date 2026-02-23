# Quick Start Guide - Running MeetingIQ on Localhost

## 🚀 Quick Setup (5 minutes)

### Step 1: Install Python Dependencies

```bash
# Navigate to project directory
cd meeting-iq

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies (this may take 10-15 minutes)
pip install -r requirements.txt
```

### Step 2: Install Additional Models

```bash
# Install spaCy English model (required for NLP)
python -m spacy download en_core_web_sm

# Note: Whisper and other models will auto-download on first use
```

### Step 3: Run Streamlit Dashboard

```bash
# From the meeting-iq directory
streamlit run app/main.py
```

The dashboard will automatically open in your browser at: `http://localhost:8501`

### Step 4: (Optional) Run FastAPI Backend

Open a new terminal and run:

```bash
# Activate virtual environment (if not already)
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # Mac/Linux

# Navigate to api directory
cd api

# Run FastAPI server
python main.py
```

The API will be available at: `http://localhost:8000`
API documentation: `http://localhost:8000/docs`

## 📝 What You'll See

### Streamlit Dashboard Pages:
1. **Main Page**: Overview with efficiency score, engagement metrics, timeline
2. **📊 Analysis**: Detailed analysis with charts and graphs
3. **🎬 Live Monitor**: Real-time monitoring interface (simulated)
4. **👥 Profiles**: Personality profiles and team insights
5. **🕸️ Network**: Interactive conversation network graph
6. **📧 Follow-up**: Action item tracking and email generation

## 🔧 Troubleshooting

### Common Issues:

**1. Missing spaCy model:**
```bash
python -m spacy download en_core_web_sm
```

**2. Port already in use:**
```bash
# Change port for Streamlit
streamlit run app/main.py --server.port 8502

# Change port for FastAPI (edit api/main.py)
# Change: uvicorn.run(app, host="0.0.0.0", port=8001)
```

**3. dlib installation fails (Windows):**
```bash
# Try installing cmake first
pip install cmake
pip install dlib

# Or skip dlib for now (not critical for basic functionality)
```

**4. pyannote.audio requires HuggingFace token:**
- Create account at https://huggingface.co
- Accept terms at https://huggingface.co/pyannote/speaker-diarization-3.1
- Get token from https://huggingface.co/settings/tokens
- Create `.env` file with: `PYANNOTE_TOKEN=your_token_here`

**5. Module not found errors:**
```bash
# Make sure you're in the meeting-iq directory
# And virtual environment is activated
pip install -r requirements.txt --upgrade
```

## 🎯 Testing with Sample Data

Since the full analysis requires actual video/audio files, the dashboard includes:
- **Demo mode**: Shows sample data when no file is uploaded
- **Upload feature**: Upload your own meeting video/audio files

### Testing the Upload Feature:
1. Click "Upload Meeting Video/Audio" in the sidebar
2. Select a video/audio file (mp4, mp3, wav, etc.)
3. Click "🔍 Analyze Meeting"
4. Wait for analysis (may take a few minutes for larger files)

## 📊 Demo Features Available Immediately:

Even without uploading a file, you can explore:
- ✅ Dashboard layout and navigation
- ✅ Chart visualizations (with sample data)
- ✅ Real-time monitoring interface
- ✅ Network graph visualization
- ✅ Email generation templates
- ✅ Action item tracking interface

## 🔄 Development Mode

For active development:

```bash
# Streamlit with auto-reload
streamlit run app/main.py --server.runOnSave true

# FastAPI with auto-reload
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

## 📚 Next Steps

1. **Explore the Dashboard**: Navigate through all 5 pages
2. **Upload a Test File**: Try with a short meeting video/audio
3. **Check API Docs**: Visit `http://localhost:8000/docs` for API documentation
4. **Read the Code**: Explore `src/` directory to understand the modules

## 💡 Tips

- Start with the main dashboard page to see overview metrics
- The "Live Monitor" page shows simulated real-time data
- All visualizations use Plotly for interactivity
- API endpoints are documented at `/docs` when FastAPI is running

## 🆘 Need Help?

- Check the README.md for detailed documentation
- Review error messages in the terminal
- Ensure all dependencies are installed correctly
- Check that Python version is 3.8 or higher: `python --version`
