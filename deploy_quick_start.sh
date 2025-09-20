#!/bin/bash

# 🚀 Quick Start Deployment Script for AI Trading Platform
# This script deploys your platform using Vercel + Railway + Supabase

set -e  # Exit on any error

echo "🚀 Starting Quick Start Deployment..."
echo "======================================"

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

# Check prerequisites
check_prerequisites() {
    print_status "Checking prerequisites..."
    
    # Check if Node.js is installed
    if ! command -v node &> /dev/null; then
        print_error "Node.js is not installed. Please install Node.js first."
        exit 1
    fi
    
    # Check if npm is installed
    if ! command -v npm &> /dev/null; then
        print_error "npm is not installed. Please install npm first."
        exit 1
    fi
    
    # Check if Python is installed
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed. Please install Python 3 first."
        exit 1
    fi
    
    print_success "Prerequisites check passed!"
}

# Install CLI tools
install_cli_tools() {
    print_status "Installing CLI tools..."
    
    # Install Vercel CLI
    if ! command -v vercel &> /dev/null; then
        print_status "Installing Vercel CLI..."
        npm install -g vercel
    else
        print_status "Vercel CLI already installed"
    fi
    
    # Install Railway CLI
    if ! command -v railway &> /dev/null; then
        print_status "Installing Railway CLI..."
        npm install -g @railway/cli
    else
        print_status "Railway CLI already installed"
    fi
    
    print_success "CLI tools installed!"
}

# Deploy frontend to Vercel
deploy_frontend() {
    print_status "Deploying frontend to Vercel..."
    
    cd trading-platform/frontend
    
    # Check if vercel.json exists, if not create it
    if [ ! -f "vercel.json" ]; then
        print_status "Creating vercel.json configuration..."
        cat > vercel.json << EOF
{
  "buildCommand": "npm run build",
  "outputDirectory": ".next",
  "framework": "nextjs",
  "functions": {
    "app/**/*.ts": {
      "maxDuration": 30
    }
  },
  "headers": [
    {
      "source": "/(.*)",
      "headers": [
        {
          "key": "X-Frame-Options",
          "value": "DENY"
        },
        {
          "key": "X-Content-Type-Options",
          "value": "nosniff"
        }
      ]
    }
  ]
}
EOF
    fi
    
    # Deploy to Vercel
    print_status "Running Vercel deployment..."
    vercel --prod --yes
    
    # Get the deployment URL
    FRONTEND_URL=$(vercel ls --prod | grep -o 'https://[^[:space:]]*' | head -1)
    
    if [ -z "$FRONTEND_URL" ]; then
        print_warning "Could not get frontend URL automatically. Please check Vercel dashboard."
    else
        print_success "Frontend deployed to: $FRONTEND_URL"
        echo "FRONTEND_URL=$FRONTEND_URL" > .env.deployment
    fi
    
    cd ../..
}

# Deploy backend to Railway
deploy_backend() {
    print_status "Deploying backend to Railway..."
    
    cd trading-platform/backend
    
    # Create Procfile if it doesn't exist
    if [ ! -f "Procfile" ]; then
        print_status "Creating Procfile..."
        echo "web: gunicorn app:app --bind 0.0.0.0:\$PORT --workers 4" > Procfile
    fi
    
    # Add gunicorn to requirements if not present
    if ! grep -q "gunicorn" requirements.txt; then
        print_status "Adding gunicorn to requirements.txt..."
        echo "gunicorn==21.2.0" >> requirements.txt
    fi
    
    # Initialize Railway project
    if [ ! -f ".railway" ]; then
        print_status "Initializing Railway project..."
        railway init --yes
    fi
    
    # Deploy to Railway
    print_status "Running Railway deployment..."
    railway up
    
    # Get the deployment URL
    BACKEND_URL=$(railway status | grep -o 'https://[^[:space:]]*' | head -1)
    
    if [ -z "$BACKEND_URL" ]; then
        print_warning "Could not get backend URL automatically. Please check Railway dashboard."
    else
        print_success "Backend deployed to: $BACKEND_URL"
        echo "BACKEND_URL=$BACKEND_URL" >> ../.env.deployment
    fi
    
    cd ../..
}

# Setup environment variables
setup_environment_variables() {
    print_status "Setting up environment variables..."
    
    # Load existing environment variables
    if [ -f ".env" ]; then
        source .env
    fi
    
    # Create environment variables file for deployment
    cat > .env.deployment << EOF
# Deployment URLs
FRONTEND_URL=${FRONTEND_URL:-"https://your-frontend.vercel.app"}
BACKEND_URL=${BACKEND_URL:-"https://your-backend.railway.app"}

# Supabase Configuration
SUPABASE_URL=https://mxplhrjvulzqbxawcoyx.supabase.co
SUPABASE_SERVICE_ROLE_KEY=${SUPABASE_SERVICE_ROLE_KEY:-"your-service-role-key"}

# API Keys (Update these with your actual keys)
ALPACA_API_KEY=${ALPACA_API_KEY:-"your-alpaca-api-key"}
ALPACA_SECRET_KEY=${ALPACA_SECRET_KEY:-"your-alpaca-secret-key"}
NEWS_API_KEY=${NEWS_API_KEY:-"your-news-api-key"}
ALPHA_VANTAGE_API_KEY=${ALPHA_VANTAGE_API_KEY:-"your-alpha-vantage-api-key"}
GEMINI_API_KEY=${GEMINI_API_KEY:-"your-gemini-api-key"}

# Security
JWT_SECRET=${JWT_SECRET:-"your-super-secure-jwt-secret-$(date +%s)"}
RATE_LIMIT_ENABLED=true
MAX_REQUESTS_PER_MINUTE=60

# Monitoring
PROMETHEUS_ENABLED=true
LOG_LEVEL=INFO
EOF
    
    print_success "Environment variables configured!"
    print_warning "Please update the API keys in .env.deployment with your actual values"
}

# Test deployment
test_deployment() {
    print_status "Testing deployment..."
    
    if [ -f ".env.deployment" ]; then
        source .env.deployment
        
        # Test backend health
        if [ ! -z "$BACKEND_URL" ]; then
            print_status "Testing backend health endpoint..."
            if curl -s "$BACKEND_URL/health" > /dev/null; then
                print_success "Backend health check passed!"
            else
                print_warning "Backend health check failed. Please check Railway logs."
            fi
            
            # Test metrics endpoint
            print_status "Testing metrics endpoint..."
            if curl -s "$BACKEND_URL/metrics" > /dev/null; then
                print_success "Metrics endpoint working!"
            else
                print_warning "Metrics endpoint failed. Please check Railway logs."
            fi
        fi
        
        # Test frontend
        if [ ! -z "$FRONTEND_URL" ]; then
            print_status "Testing frontend..."
            if curl -s "$FRONTEND_URL" > /dev/null; then
                print_success "Frontend is accessible!"
            else
                print_warning "Frontend test failed. Please check Vercel dashboard."
            fi
        fi
    else
        print_warning "No deployment URLs found. Please check deployment logs."
    fi
}

# Display deployment summary
show_summary() {
    print_status "Deployment Summary"
    echo "===================="
    
    if [ -f ".env.deployment" ]; then
        source .env.deployment
        echo "Frontend URL: ${FRONTEND_URL:-"Not deployed"}"
        echo "Backend URL: ${BACKEND_URL:-"Not deployed"}"
        echo "Database: Supabase (https://mxplhrjvulzqbxawcoyx.supabase.co)"
    fi
    
    echo ""
    echo "Next Steps:"
    echo "1. Update API keys in Railway environment variables"
    echo "2. Configure CORS in backend to allow frontend domain"
    echo "3. Test the complete application flow"
    echo "4. Set up monitoring and alerts"
    echo ""
    echo "Cost Estimate: ~$5/month (Railway) + Free tiers (Vercel, Supabase)"
}

# Main deployment flow
main() {
    echo "🚀 AI Trading Platform - Quick Start Deployment"
    echo "=============================================="
    echo ""
    
    check_prerequisites
    install_cli_tools
    deploy_frontend
    deploy_backend
    setup_environment_variables
    test_deployment
    show_summary
    
    print_success "Deployment completed! 🎉"
    print_status "Check the deployment summary above for next steps."
}

# Run main function
main "$@" 