#!/bin/bash
# Linux/Mac script to run Streamlit dashboard

echo "Starting MeetingIQ Dashboard..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Creating..."
    python3 -m venv venv
    echo "Installing dependencies..."
    source venv/bin/activate
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

# Check if spaCy model is installed
python -c "import spacy; spacy.load('en_core_web_sm')" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "spaCy English model not found. Installing..."
    python -m spacy download en_core_web_sm
fi

# Run Streamlit
echo ""
echo "Starting Streamlit dashboard on http://localhost:8501"
echo ""
streamlit run app/main.py
