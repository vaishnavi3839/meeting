# 🚀 Quick Start Guide - Run MeetingIQ in 3 Steps

## ✅ Prerequisites Check

Your Python version: **3.11.9** ✅ (Perfect!)

## 📋 Step-by-Step Instructions

### Step 1: Install Dependencies (5 minutes)

Open PowerShell or Command Prompt in the `meeting-iq` folder and run:

```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# If you get an execution policy error, run this first:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then activate again
.\venv\Scripts\Activate.ps1

# Install dependencies (this takes 5-10 minutes)
pip install streamlit pandas plotly
pip install opencv-python mediapipe
pip install transformers torch torchaudio
pip install spacy networkx scikit-learn numpy

# OR install everything at once:
pip install -r requirements.txt
```

**Note**: Some packages like `dlib`, `deepface`, `pyannote.audio` might take longer or need special setup. The dashboard will work without them initially.

### Step 2: Install spaCy Model (1 minute)

```powershell
python -m spacy download en_core_web_sm
```

### Step 3: Run the Dashboard! 🎉

```powershell
# Make sure virtual environment is activated
.\venv\Scripts\Activate.ps1

# Run Streamlit
streamlit run app/main.py
```

**That's it!** The dashboard will automatically open in your browser at:
👉 **http://localhost:8501**

## 🎯 What to Expect

1. **Browser opens automatically** with the MeetingIQ dashboard
2. **Main page** shows:
   - Welcome message
   - Upload area in sidebar
   - Sample metrics (even without uploading files)
3. **5 pages available** in the sidebar:
   - 📊 Analysis
   - 🎬 Live Monitor
   - 👥 Profiles
   - 🕸️ Network
   - 📧 Follow-up

## 💡 Testing Without Video Files

**Good news!** The dashboard works in **demo mode** with sample data. You can:
- ✅ Navigate all pages
- ✅ See sample visualizations
- ✅ Test all features
- ✅ Upload files later when ready

## 🔧 Troubleshooting

### If streamlit command not found:
```powershell
# Make sure virtual environment is activated
.\venv\Scripts\Activate.ps1

# Reinstall streamlit
pip install streamlit --upgrade
```

### If port 8501 is busy:
```powershell
streamlit run app/main.py --server.port 8502
```

### If import errors occur:
```powershell
# Install missing packages one by one
pip install streamlit pandas plotly opencv-python
```

### For minimal setup (UI only):
```powershell
# Just install essentials for the dashboard UI
pip install streamlit pandas plotly
streamlit run app/main.py
```
This will show the UI but some analysis features won't work.

## 🎬 Alternative: Use the Batch File

Simply double-click: **`run_dashboard.bat`**

Or in PowerShell:
```powershell
.\run_dashboard.bat
```

## 📊 Dashboard Features You'll See

Even without uploading a file, you can explore:

1. **Main Dashboard**: Overview metrics and charts
2. **Analysis Page**: Detailed visualizations
3. **Live Monitor**: Simulated real-time data
4. **Profiles Page**: Sample personality profiles
5. **Network Graph**: Conversation network visualization
6. **Follow-up Page**: Email generation and action tracking

## 🆘 Still Having Issues?

1. **Check Python version**: `python --version` (need 3.8+)
2. **Verify virtual environment is activated**: Should show `(venv)` in prompt
3. **Check terminal output**: Error messages will guide you
4. **Try minimal install**: Just install streamlit, pandas, plotly first

## 🎉 Success!

Once the dashboard opens, you should see:
- ✅ MeetingIQ title at the top
- ✅ Sidebar with upload option
- ✅ Welcome message on main page
- ✅ Navigation to 5 different pages

**You're all set!** 🚀
