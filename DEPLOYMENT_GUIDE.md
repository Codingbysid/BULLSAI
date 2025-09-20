# Deployment Guide for AI Investment Assistant

This guide covers deploying both the frontend (Next.js) and backend (Flask) components of the trading bot.

## Frontend Deployment (Vercel)

### Prerequisites
- Vercel account (free tier available at vercel.com)
- Git repository for your project

### Steps to Deploy Frontend

1. **Install Vercel CLI** (optional but recommended):
   ```bash
   npm i -g vercel
   ```

2. **Navigate to frontend directory**:
   ```bash
   cd trading-platform/frontend
   ```

3. **Deploy to Vercel**:
   
   Option A - Using CLI:
   ```bash
   vercel
   ```
   
   Option B - Using Git:
   - Push your code to GitHub/GitLab/Bitbucket
   - Import project at vercel.com/new
   - Select your repository
   - Configure build settings (already set in vercel.json)

4. **Configure Environment Variables** in Vercel Dashboard:
   - `NEXT_PUBLIC_SUPABASE_URL`: Your Supabase URL
   - `NEXT_PUBLIC_SUPABASE_ANON_KEY`: Your Supabase anon key
   - `NEXT_PUBLIC_API_URL`: Your backend API URL (e.g., https://your-backend.herokuapp.com/api)

## Backend Deployment Options

### Option 1: Railway.app (Recommended for Flask + Redis)

1. **Create Railway account** at railway.app

2. **Deploy Flask Backend**:
   ```bash
   # Install Railway CLI
   npm i -g @railway/cli
   
   # Navigate to backend directory
   cd trading-platform/backend
   
   # Deploy
   railway login
   railway init
   railway up
   ```

3. **Add Redis service** in Railway dashboard

4. **Set Environment Variables** in Railway:
   - All API keys from .env (except REDIS_* which Railway provides)
   - `REDIS_URL`: Provided by Railway

### Option 2: Heroku (Alternative)

1. **Create Procfile** in backend directory:
   ```
   web: gunicorn app:app
   ```

2. **Create requirements.txt** update:
   ```bash
   echo "gunicorn==21.2.0" >> requirements.txt
   ```

3. **Deploy to Heroku**:
   ```bash
   heroku create your-app-name
   heroku addons:create heroku-redis:hobby-dev
   git push heroku main
   ```

### Option 3: AWS/GCP/Azure (Production-grade)

For production deployments, consider:
- **AWS**: EC2 + ElastiCache (Redis) + RDS
- **GCP**: Cloud Run + Memory Store + Cloud SQL
- **Azure**: App Service + Azure Cache + Azure Database

## Security Considerations

### Before Deployment:

1. **Create production .env**:
   ```bash
   # Never commit .env files
   cp .env .env.production
   # Update with production values
   ```

2. **Update API URLs** in frontend to use HTTPS

3. **Enable CORS** properly in Flask backend:
   ```python
   CORS(app, origins=['https://your-frontend.vercel.app'])
   ```

4. **Set up rate limiting** and authentication

5. **Use environment-specific configurations**

## Post-Deployment Checklist

- [ ] Frontend accessible via HTTPS
- [ ] Backend API endpoints working
- [ ] Redis connection established
- [ ] All API keys configured
- [ ] CORS configured correctly
- [ ] Error monitoring set up (e.g., Sentry)
- [ ] SSL certificates active
- [ ] Database backups configured
- [ ] Logging and monitoring active

## Testing Deployment

1. **Test frontend**:
   ```bash
   curl https://your-app.vercel.app
   ```

2. **Test backend health**:
   ```bash
   curl https://your-backend.railway.app/api/health
   ```

3. **Test full integration**:
   - Visit your frontend URL
   - Check dashboard loads
   - Verify API calls work

## Monitoring & Maintenance

1. **Set up monitoring**:
   - Vercel Analytics (frontend)
   - Railway/Heroku metrics (backend)
   - External monitoring (e.g., UptimeRobot)

2. **Regular maintenance**:
   - Update dependencies
   - Rotate API keys
   - Monitor logs
   - Scale resources as needed

## Rollback Strategy

1. **Frontend**: Vercel provides instant rollback
2. **Backend**: Keep previous deployment tags/commits

## Support

- Frontend issues: Check Vercel logs
- Backend issues: Check Railway/Heroku logs
- API issues: Verify environment variables
