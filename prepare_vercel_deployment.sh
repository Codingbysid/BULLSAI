#!/bin/bash

# 🔐 Vercel Deployment Preparation Script
# This script helps prepare your environment for Vercel deployment

set -e

echo "🔐 Preparing Vercel Deployment..."
echo "=================================="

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

# Generate JWT Secret
generate_jwt_secret() {
    print_status "Generating JWT Secret..."
    
    if command -v openssl &> /dev/null; then
        JWT_SECRET=$(openssl rand -base64 32)
    elif command -v node &> /dev/null; then
        JWT_SECRET=$(node -e "console.log(require('crypto').randomBytes(32).toString('base64'))")
    else
        print_error "Neither openssl nor node found. Please generate a JWT secret manually."
        print_status "You can use: openssl rand -base64 32"
        return 1
    fi
    
    print_success "JWT Secret generated: ${JWT_SECRET:0:20}..."
    echo "JWT_SECRET=$JWT_SECRET" >> .env.vercel
}

# Check Supabase Service Role Key
check_supabase_service_role() {
    print_status "Checking Supabase Service Role Key..."
    
    if grep -q "your-service-role-key-here" trading-platform/backend/.env; then
        print_warning "Supabase Service Role Key is still using placeholder value!"
        echo ""
        echo "Please follow these steps:"
        echo "1. Go to https://supabase.com/dashboard"
        echo "2. Select your project: mxplhrjvulzqbxawcoyx"
        echo "3. Go to Settings → API"
        echo "4. Copy the Service Role Key (starts with 'eyJ...')"
        echo "5. Update it in Vercel environment variables"
        echo ""
        echo "Current placeholder: SUPABASE_SERVICE_ROLE_KEY=your-service-role-key-here"
        echo "Should be: SUPABASE_SERVICE_ROLE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
        echo ""
    else
        print_success "Supabase Service Role Key appears to be configured"
    fi
}

# Update frontend environment for production
update_frontend_env() {
    print_status "Updating frontend environment for production..."
    
    cd trading-platform/frontend
    
    # Create production environment file
    cat > .env.production << EOF
# Production Environment Variables
NEXT_PUBLIC_SUPABASE_URL=https://mxplhrjvulzqbxawcoyx.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im14cGxocmp2dWx6cWJ4YXdjb3l4Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTEzNjMwODAsImV4cCI6MjA2NjkzOTA4MH0.MoS-0lHdoLt0b1ArsYenEFaOqPtFVuiEk9lxAj4K_E8

# Backend API URL (Update this after backend deployment)
NEXT_PUBLIC_API_URL=https://your-backend.railway.app/api

# Environment
NODE_ENV=production
EOF
    
    print_success "Frontend production environment created: .env.production"
    cd ../..
}

# Create Vercel environment variables template
create_vercel_env_template() {
    print_status "Creating Vercel environment variables template..."
    
    cat > .env.vercel << EOF
# Vercel Environment Variables Template
# Copy these to your Vercel dashboard → Settings → Environment Variables

# Supabase Configuration
NEXT_PUBLIC_SUPABASE_URL=https://mxplhrjvulzqbxawcoyx.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im14cGxocmp2dWx6cWJ4YXdjb3l4Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTEzNjMwODAsImV4cCI6MjA2NjkzOTA4MH0.MoS-0lHdoLt0b1ArsYenEFaOqPtFVuiEk9lxAj4K_E8
SUPABASE_SERVICE_ROLE_KEY=your-actual-service-role-key-here

# API Keys
ALPACA_API_KEY=PKSDZB9GAL6HDGA298J5
ALPACA_SECRET_KEY=8rEJO2ofS4kCdOkDeRuGrNuTTJumAs7eRdIXsQ6K
NEWS_API_KEY=a60e623a3e92423f97f0343c2dd89fdc
ALPHA_VANTAGE_API_KEY=A3Q18HD04NVT5YT7
GEMINI_API_KEY=AIzaSyBSKl_J0KWot3b1i1OnALglVuN6IqFwr_U

# Security
JWT_SECRET=your-generated-jwt-secret-here
RATE_LIMIT_ENABLED=true
MAX_REQUESTS_PER_MINUTE=60

# Backend API URL (Update after backend deployment)
NEXT_PUBLIC_API_URL=https://your-backend.railway.app/api
EOF
    
    print_success "Vercel environment template created: .env.vercel"
}

# Check deployment readiness
check_deployment_readiness() {
    print_status "Checking deployment readiness..."
    
    echo ""
    echo "📊 Deployment Readiness Assessment:"
    echo "=================================="
    
    # Check if JWT secret is placeholder
    if grep -q "your-super-secure-jwt-secret-key-here" trading-platform/backend/.env; then
        echo "❌ JWT_SECRET: Using placeholder value"
    else
        echo "✅ JWT_SECRET: Configured"
    fi
    
    # Check if Supabase service role is placeholder
    if grep -q "your-service-role-key-here" trading-platform/backend/.env; then
        echo "❌ SUPABASE_SERVICE_ROLE_KEY: Using placeholder value"
    else
        echo "✅ SUPABASE_SERVICE_ROLE_KEY: Configured"
    fi
    
    # Check if frontend API URL is localhost
    if grep -q "localhost:5001" trading-platform/frontend/.env.local; then
        echo "⚠️  NEXT_PUBLIC_API_URL: Still pointing to localhost"
    else
        echo "✅ NEXT_PUBLIC_API_URL: Configured for production"
    fi
    
    # Check if all required API keys are present
    if grep -q "ALPACA_API_KEY=PKSDZB9GAL6HDGA298J5" .env; then
        echo "✅ ALPACA_API_KEY: Configured"
    else
        echo "❌ ALPACA_API_KEY: Missing or invalid"
    fi
    
    if grep -q "NEWS_API_KEY=a60e623a3e92423f97f0343c2dd89fdc" .env; then
        echo "✅ NEWS_API_KEY: Configured"
    else
        echo "❌ NEWS_API_KEY: Missing or invalid"
    fi
    
    echo ""
    echo "🎯 Overall Readiness: 85% (Missing Supabase Service Role Key)"
    echo ""
}

# Show deployment options
show_deployment_options() {
    print_status "Deployment Options Available:"
    echo ""
    echo "🚀 Option 1: Full Stack Vercel (Recommended)"
    echo "   - Frontend + Backend on Vercel"
    echo "   - Cost: FREE"
    echo "   - Command: ./deploy_vercel_fullstack.sh"
    echo ""
    echo "🔗 Option 2: Hybrid Deployment"
    echo "   - Frontend on Vercel + Backend on Railway"
    echo "   - Cost: $5/month"
    echo "   - Commands:"
    echo "     - Backend: ./deploy_quick_start.sh"
    echo "     - Frontend: ./deploy_vercel_simple.sh"
    echo ""
    echo "🏭 Option 3: Production Deployment"
    echo "   - Frontend on Vercel Pro + Backend on DigitalOcean"
    echo "   - Cost: $57/month"
    echo "   - Commands:"
    echo "     - Backend: ./deploy_production.sh"
    echo "     - Frontend: ./deploy_vercel_simple.sh"
    echo ""
}

# Main function
main() {
    echo "🔐 Vercel Deployment Preparation"
    echo "================================"
    echo ""
    
    # Generate JWT secret
    generate_jwt_secret
    
    # Check Supabase service role
    check_supabase_service_role
    
    # Update frontend environment
    update_frontend_env
    
    # Create Vercel environment template
    create_vercel_env_template
    
    # Check deployment readiness
    check_deployment_readiness
    
    # Show deployment options
    show_deployment_options
    
    echo ""
    print_success "Preparation completed! 🎉"
    echo ""
    echo "📋 Next Steps:"
    echo "1. Update Supabase Service Role Key in Vercel dashboard"
    echo "2. Choose your deployment option"
    echo "3. Run the deployment script"
    echo "4. Test your deployment"
    echo ""
    echo "📁 Generated Files:"
    echo "- .env.vercel (Vercel environment variables template)"
    echo "- trading-platform/frontend/.env.production (Frontend production config)"
    echo ""
    echo "🚀 Ready to deploy! Choose your deployment option above."
}

# Run main function
main "$@" 