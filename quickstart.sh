#!/bin/bash
# Morocco Regulatory Intelligence Platform - Quick Start Script

echo "🇲🇦 Morocco Regulatory Intelligence Platform - Quick Start"
echo "============================================================"
echo ""

# Check Python version
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.10 or higher."
    exit 1
fi

python_version=$(python3 --version | awk '{print $2}')
echo "✓ Python $python_version found"
echo ""

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt --break-system-packages

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi
echo ""

# Setup database
echo "Setting up database..."
python3 main.py --mode=setup

if [ $? -eq 0 ]; then
    echo "✓ Database initialized"
else
    echo "❌ Database setup failed"
    exit 1
fi
echo ""

# Run test
echo "Running test suite..."
python3 test_example.py

if [ $? -eq 0 ]; then
    echo ""
    echo "✓ Test suite passed!"
else
    echo "❌ Tests failed"
    exit 1
fi
echo ""

# Success
echo "============================================================"
echo "✓ Setup Complete!"
echo ""
echo "Next steps:"
echo "  1. Start crawling: python3 main.py --mode=crawl"
echo "  2. Process documents: python3 main.py --mode=process"
echo "  3. Launch dashboard: streamlit run dashboard.py"
echo ""
echo "For detailed instructions, see SETUP_GUIDE.md"
echo "============================================================"
