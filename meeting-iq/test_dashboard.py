"""Quick test to verify dashboard can be imported without errors."""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

try:
    # Try to import the main app (should work without src modules)
    print("Testing dashboard import...")
    import importlib.util
    
    spec = importlib.util.spec_from_file_location(
        "app.main",
        project_root / "app" / "main.py"
    )
    
    if spec and spec.loader:
        module = importlib.util.module_from_spec(spec)
        # This will execute the imports but catch any errors
        try:
            spec.loader.exec_module(module)
            print("✅ Dashboard imports successfully!")
            print("   You can now run: streamlit run app/main.py")
        except ImportError as e:
            if "src" in str(e):
                print("⚠️  Note: src modules not available, but dashboard will run in demo mode")
                print("   You can still run: streamlit run app/main.py")
            else:
                print(f"❌ Import error: {e}")
        except Exception as e:
            print(f"❌ Error: {e}")
    else:
        print("❌ Could not load module spec")
        
except Exception as e:
    print(f"❌ Error: {e}")
