#!/bin/bash

# AI Trading Platform Startup Script
# This script starts the backend and frontend servers

set -e

echo "🚀 Starting AI Trading Platform..."
echo "=================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if we're in the right directory
if [ ! -f "requirements.txt" ] || [ ! -d "trading-platform" ]; then
    print_error "Please run this script from the root directory of the project"
    exit 1
fi

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    print_error "Node.js is not installed. Please install Node.js 16 or higher."
    exit 1
fi

# Check if npm is installed
if ! command -v npm &> /dev/null; then
    print_error "npm is not installed. Please install npm."
    exit 1
fi

print_status "Checking dependencies..."

# Install Python dependencies
print_status "Installing Python dependencies..."
pip install -r requirements.txt

# Install backend dependencies
print_status "Installing backend dependencies..."
cd trading-platform/backend
pip install -r requirements.txt
cd ../..

# Install frontend dependencies
print_status "Installing frontend dependencies..."
cd trading-platform/frontend
npm install
cd ../..

print_success "Dependencies installed successfully!"

# Start Redis (if not already running)
print_status "Checking Redis..."
if ! pgrep -x "redis-server" > /dev/null; then
    print_warning "Redis is not running. Starting Redis..."
    if command -v redis-server &> /dev/null; then
        redis-server --daemonize yes
        print_success "Redis started successfully!"
    else
        print_warning "Redis not found. Please install Redis or start it manually."
        print_warning "The application will work without Redis but with limited functionality."
    fi
else
    print_success "Redis is already running!"
fi

# Function to start backend
start_backend() {
    print_status "Starting backend server..."
    cd trading-platform/backend
    
    # Set environment variables
    export FLASK_ENV=development
    export FLASK_DEBUG=1
    
    # Start the Flask app
    python app.py &
    BACKEND_PID=$!
    
    # Wait for backend to start (AI models take time to load)
    print_status "Waiting for backend to initialize (this may take 15-20 seconds)..."
    sleep 15
    
    # Check if backend is running with retries
    for i in {1..5}; do
        if curl -s http://localhost:5001/api/health > /dev/null; then
            print_success "Backend server started successfully on http://localhost:5001"
            break
        else
            if [ $i -eq 5 ]; then
                print_error "Backend server failed to start after multiple attempts"
                kill $BACKEND_PID 2>/dev/null || true
                exit 1
            fi
            print_status "Backend still starting... waiting 3 more seconds (attempt $i/5)"
            sleep 3
        fi
    done
    
    cd ../..
}

# Function to start frontend
start_frontend() {
    print_status "Starting frontend server..."
    cd trading-platform/frontend
    
    # Start Next.js development server
    npm run dev &
    FRONTEND_PID=$!
    
    # Wait for frontend to start
    print_status "Waiting for frontend to start..."
    sleep 10
    
    # Check if frontend is running with retries
    for i in {1..3}; do
        if curl -s http://localhost:3000 > /dev/null; then
            print_success "Frontend server started successfully on http://localhost:3000"
            break
        else
            if [ $i -eq 3 ]; then
                print_error "Frontend server failed to start after multiple attempts"
                kill $FRONTEND_PID 2>/dev/null || true
                exit 1
            fi
            print_status "Frontend still starting... waiting 3 more seconds (attempt $i/3)"
            sleep 3
        fi
    done
    
    cd ../..
}

# Function to cleanup on exit
cleanup() {
    print_status "Shutting down servers..."
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
        print_status "Backend server stopped"
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
        print_status "Frontend server stopped"
    fi
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Start servers
start_backend
start_frontend

print_success "🎉 AI Trading Platform is now running!"
echo ""
echo "📊 Backend API: http://localhost:5001"
echo "🌐 Frontend: http://localhost:3000"
echo ""
echo "📋 Available endpoints:"
echo "   - Health check: http://localhost:5001/api/health"
echo "   - Portfolio: http://localhost:5001/api/portfolio/default"
echo "   - Analysis: http://localhost:5001/api/analysis"
echo "   - Recommendations: http://localhost:5001/api/recommendations"
echo ""
echo "Press Ctrl+C to stop all servers"

# Keep the script running
wait 