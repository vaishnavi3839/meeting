# 🚀 How to Run MeetingIQ on Localhost

## ✅ You're Almost There!

Your virtual environment is already created! Just follow these simple steps:

## 📋 Option 1: Easiest Way (Double-Click)

Simply **double-click** the file:
```
run.bat
```

This will automatically:
- ✅ Activate the virtual environment
- ✅ Install required packages if needed
- ✅ Start the Streamlit dashboard
- ✅ Open your browser automatically

## 📋 Option 2: Manual Commands (PowerShell/Command Prompt)

Open PowerShell or Command Prompt in the `meeting-iq` folder and run:

```powershell
# Step 1: Activate virtual environment
.\venv\Scripts\Activate.ps1

# If you get an execution policy error, run this first:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then activate again
.\venv\Scripts\Activate.ps1

# Step 2: Install essential packages (if not already installed)
pip install streamlit pandas plotly

# Step 3: Run the dashboard
streamlit run app/main.py
```

## 🎯 What Happens Next

1. **Terminal shows**: "You can now view your Streamlit app in your browser"
2. **Browser opens automatically** to: `http://localhost:8501`
3. **You see the MeetingIQ dashboard** with:
   - Welcome screen
   - Upload area in sidebar
   - Navigation to 5 pages

## 🎉 Dashboard Features (No File Upload Needed!)

The dashboard works with **sample data** even without uploading files:

1. **📊 Main Page**: Overview with metrics and charts
2. **📊 Analysis**: Detailed visualizations  
3. **🎬 Live Monitor**: Real-time monitoring interface
4. **👥 Profiles**: Personality profiles and team insights
5. **🕸️ Network**: Interactive conversation network graph
6. **📧 Follow-up**: Action items and email generation

## 🔧 Quick Troubleshooting

### "streamlit: command not found"
```powershell
# Make sure virtual environment is activated (you should see (venv) in prompt)
.\venv\Scripts\Activate.ps1
pip install streamlit --upgrade
```

### Port 8501 is already in use
```powershell
# Use a different port
streamlit run app/main.py --server.port 8502
```

### Module import errors
```powershell
# Install missing packages
pip install streamlit pandas plotly opencv-python
```

### Execution policy error (PowerShell)
```powershell
# Run this once
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Or use Command Prompt instead of PowerShell
```

## 📚 Next Steps

1. ✅ **Explore the dashboard** - Click through all 5 pages
2. ✅ **Try sample data** - Works without uploading files
3. ✅ **Upload a test file** - Try a short video/audio when ready
4. ✅ **Check API** - Run `run_api.bat` for FastAPI backend

## 🆘 Still Having Issues?

1. **Check Python version**: `python --version` (need 3.8+)
2. **Verify venv is activated**: Should show `(venv)` in prompt
3. **Check terminal output**: Error messages will help identify issues
4. **Try minimal setup**: Just install streamlit and pandas first

## ✨ Success Indicators

When it works, you'll see:
- ✅ Terminal shows: "Network URL: http://localhost:8501"
- ✅ Browser opens automatically
- ✅ Dashboard loads with MeetingIQ title
- ✅ Sidebar shows upload option
- ✅ Navigation menu with 5 pages

---

**Ready?** Just run `streamlit run app/main.py` or double-click `run.bat`! 🚀
