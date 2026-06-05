#!/bin/bash
set -e

echo "🎨 PIXELFORGE_AI Installer"
echo "=========================="

# Check OS
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "✅ Linux detected"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    echo "✅ macOS detected"
else
    echo "⚠️ Windows detected - please use manual installation"
    exit 1
fi

# Install system dependencies
echo "📦 Installing system dependencies..."
if command -v apt-get &> /dev/null; then
    sudo apt-get update
    sudo apt-get install -y python3 python3-pip python3-venv nodejs npm
elif command -v yum &> /dev/null; then
    sudo yum install -y python3 python3-pip nodejs npm
elif command -v brew &> /dev/null; then
    brew install python node
fi

# Check MongoDB
if ! command -v mongod &> /dev/null; then
    echo "⚠️ MongoDB not found. Please install MongoDB first."
    echo "   Ubuntu: sudo apt install mongodb-org"
    echo "   macOS: brew install mongodb-community"
fi

# Setup backend
echo "🐍 Setting up Python backend..."
cd backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Setup frontend
echo "⚛️ Setting up React frontend..."
cd ../frontend
if command -v yarn &> /dev/null; then
    yarn install
else
    npm install
fi

echo ""
echo "✅ Installation complete!"
echo ""
echo "Next steps:"
echo "1. Copy backend/.env.example to backend/.env and configure"
echo "2. Start MongoDB: sudo systemctl start mongod"
echo "3. Start backend: cd backend && source venv/bin/activate && uvicorn app.main:app --port 8888"
echo "4. Start frontend: cd frontend && npm run dev"
echo ""
echo "🌐 Access at http://localhost:5173"
