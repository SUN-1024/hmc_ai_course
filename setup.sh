#!/bin/bash

# ================================================
# AI Lab Platform - Development Setup Script
# ================================================

set -e  # Exit on error

echo "🚀 Setting up AI Lab Platform development environment..."

# Color output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo ""
echo "📋 Checking prerequisites..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed!${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo -e "${GREEN}✅ Python ${PYTHON_VERSION} found${NC}"

# Backend setup
echo ""
echo "🔧 Setting up backend..."
cd backend

# Create virtual environment
if [ ! -d ".venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv .venv
    echo -e "${GREEN}✅ Virtual environment created${NC}"
else
    echo -e "${YELLOW}⚠️  Virtual environment already exists${NC}"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo -e "${GREEN}✅ Dependencies installed${NC}"

# Create storage directories
echo "Creating storage directories..."
mkdir -p ../storage/ai-course ../storage/ai-course-temp
echo -e "${GREEN}✅ Storage directories created${NC}"

# Check .env file
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️  No .env file found, copying from .env.example${NC}"
    cp .env.example .env
    echo -e "${YELLOW}⚠️  Please review and update .env file with your settings!${NC}"
fi

cd ..

# Frontend setup
echo ""
echo "🎨 Setting up frontend..."
cd frontend

if ! command -v npm &> /dev/null; then
    echo -e "${RED}❌ npm is not installed!${NC}"
    echo "Please install Node.js and npm first"
    exit 1
fi

echo "Installing frontend dependencies..."
npm install
echo -e "${GREEN}✅ Frontend dependencies installed${NC}"

cd ..

# Summary
echo ""
echo "================================================"
echo -e "${GREEN}✅ Setup completed successfully!${NC}"
echo "================================================"
echo ""
echo "📝 Next steps:"
echo ""
echo "1. Backend development:"
echo "   cd backend"
echo "   source .venv/bin/activate"
echo "   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo "2. Frontend development (in another terminal):"
echo "   cd frontend"
echo "   npm run dev"
echo ""
echo "3. Run tests:"
echo "   cd backend"
echo "   source .venv/bin/activate"
echo "   pytest tests/"
echo ""
echo "4. Initialize admin account:"
echo "   POST http://localhost:8000/api/v1/auth/bootstrap-admin"
echo "   Body: {\"username\": \"admin\", \"password\": \"admin123\", \"email\": \"admin@example.com\"}"
echo ""
echo "================================================"
