#!/bin/bash

# 🚀 Simple Vercel Deployment Script
# This script deploys just the frontend to Vercel

set -e  # Exit on any error

echo "🚀 Starting Simple Vercel Deployment..."
echo "======================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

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
    
    print_success "Prerequisites check passed!"
}

# Install Vercel CLI
install_vercel_cli() {
    print_status "Installing Vercel CLI..."
    
    if ! command -v vercel &> /dev/null; then
        npm install -g vercel
        print_success "Vercel CLI installed!"
    else
        print_status "Vercel CLI already installed"
    fi
}

# Deploy frontend to Vercel
deploy_frontend() {
    print_status "Deploying frontend to Vercel..."
    
    cd trading-platform/frontend
    
    # Create vercel.json if it doesn't exist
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
    
    # Update .env.local with Supabase configuration
    if [ ! -f ".env.local" ]; then
        print_status "Creating .env.local with Supabase configuration..."
        cat > .env.local << EOF
# Supabase Configuration
NEXT_PUBLIC_SUPABASE_URL=https://mxplhrjvulzqbxawcoyx.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im14cGxocmp2dWx6cWJ4YXdjb3l4Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTEzNjMwODAsImV4cCI6MjA2NjkzOTA4MH0.MoS-0lHdoLt0b1ArsYenEFaOqPtFVuiEk9lxAj4K_E8

# Backend API URL (you'll need to deploy backend separately)
NEXT_PUBLIC_API_URL=https://your-backend-url.railway.app
EOF
    fi
    
    # Install dependencies
    print_status "Installing dependencies..."
    npm install
    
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

# Test the deployment
test_deployment() {
    print_status "Testing Vercel deployment..."
    
    if [ -f ".env.deployment" ]; then
        source .env.deployment
        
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
        print_warning "No deployment URL found. Please check deployment logs."
    fi
}

# Show deployment summary
show_summary() {
    print_status "Simple Vercel Deployment Summary"
    echo "===================================="
    
    if [ -f ".env.deployment" ]; then
        source .env.deployment
        echo "Frontend URL: ${FRONTEND_URL:-"Not deployed"}"
        echo "Frontend: Next.js (Vercel)"
        echo "Database: Supabase (Cloud)"
    fi
    
    echo ""
    echo "What's Deployed:"
    echo "✅ Next.js frontend"
    echo "✅ Supabase database connection"
    echo "✅ Automatic deployments"
    echo "✅ SSL certificates"
    echo "✅ Global CDN"
    echo ""
    echo "What's NOT Deployed:"
    echo "❌ Flask backend API"
    echo "❌ AI model endpoints"
    echo "❌ Trading functionality"
    echo ""
    echo "To add backend functionality, you have options:"
    echo "1. Deploy backend separately (Railway/DigitalOcean)"
    echo "2. Use Vercel serverless functions (run deploy_vercel_fullstack.sh)"
    echo "3. Use external APIs for trading data"
    echo ""
    echo "Cost: FREE (Vercel Hobby plan)"
    echo ""
    echo "Next Steps:"
    echo "1. Update environment variables in Vercel dashboard"
    echo "2. Configure backend API URL"
    echo "3. Test frontend functionality"
    echo "4. Deploy backend separately if needed"
}

# Main deployment flow
main() {
    echo "🚀 AI Trading Platform - Simple Vercel Deployment"
    echo "================================================"
    echo ""
    
    check_prerequisites
    install_vercel_cli
    deploy_frontend
    test_deployment
    show_summary
    
    print_success "Simple Vercel deployment completed! 🎉"
    print_status "Your frontend is now live on Vercel!"
}

# Run main function
main "$@" 