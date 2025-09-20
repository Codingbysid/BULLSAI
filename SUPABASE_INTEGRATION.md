# 🚀 Supabase Integration for AI Trading Platform

This guide will help you set up and use Supabase as the primary database for your AI Trading Platform, replacing the local SQLite database with a scalable, cloud-based PostgreSQL solution.

## 📋 Table of Contents

1. [Overview](#overview)
2. [Benefits of Supabase](#benefits)
3. [Setup Instructions](#setup)
4. [Database Schema](#schema)
5. [API Integration](#api)
6. [Frontend Integration](#frontend)
7. [Real-time Features](#realtime)
8. [Migration Guide](#migration)
9. [Troubleshooting](#troubleshooting)

## 🎯 Overview

Supabase is an open-source Firebase alternative that provides:
- **PostgreSQL Database**: Full PostgreSQL database with real-time capabilities
- **Authentication**: Built-in user authentication and authorization
- **Real-time Subscriptions**: Live updates for portfolio changes
- **Row Level Security**: Secure data access control
- **Auto-generated APIs**: RESTful and GraphQL APIs
- **Dashboard**: Web-based database management interface

## ✨ Benefits

### For Your Trading Platform:
- **Scalability**: Handle thousands of users and trades
- **Real-time Updates**: Live portfolio updates across devices
- **Security**: Row-level security ensures users only see their data
- **Backup & Recovery**: Automatic backups and point-in-time recovery
- **Analytics**: Built-in analytics and monitoring
- **Multi-region**: Global deployment options

### Technical Advantages:
- **Type Safety**: Full TypeScript support
- **Real-time Subscriptions**: WebSocket connections for live data
- **Edge Functions**: Serverless functions for complex operations
- **Storage**: File storage for documents and images
- **Monitoring**: Built-in performance monitoring

## 🛠️ Setup Instructions

### Step 1: Create Supabase Project

1. Go to [https://supabase.com](https://supabase.com)
2. Sign up or log in
3. Click "New Project"
4. Choose your organization
5. Enter project details:
   - **Name**: `ai-trading-platform`
   - **Database Password**: Generate a strong password
   - **Region**: Choose closest to your users
6. Click "Create new project"

### Step 2: Get API Keys

1. In your Supabase dashboard, go to **Settings** → **API**
2. Copy the following values:
   - **Project URL** (e.g., `https://your-project.supabase.co`)
   - **anon public** key
   - **service_role** key (keep this secret!)

### Step 3: Set Environment Variables

Create or update your `.env` file:

```bash
# Supabase Configuration
SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
```

### Step 4: Run Setup Script

```bash
# Install Supabase dependencies
pip install supabase>=2.0.0

# Run the setup script
python setup_supabase.py
```

### Step 5: Verify Installation

```bash
# Test the connection
curl -X GET "https://your-project.supabase.co/rest/v1/" \
  -H "apikey: your-anon-key" \
  -H "Authorization: Bearer your-anon-key"
```

## 🗄️ Database Schema

The platform uses a comprehensive schema with the following tables:

### Core Tables

#### `user_profiles`
- Extends Supabase auth.users
- Stores user preferences, risk tolerance, investment goals
- Links to portfolios and recommendations

#### `portfolios`
- User investment portfolios
- Tracks balances, performance metrics
- Supports multiple portfolios per user

#### `portfolio_positions`
- Individual stock positions within portfolios
- Real-time price updates and P&L calculations
- Average cost basis tracking

#### `trades`
- Complete trade history
- Links to AI recommendations
- Performance tracking and analysis

#### `ai_recommendations`
- AI-generated trading recommendations
- Confidence scores and reasoning
- Model performance tracking

### Analytics Tables

#### `performance_analytics`
- Daily portfolio performance metrics
- Risk metrics (Sharpe ratio, volatility, drawdown)
- Historical performance tracking

#### `ai_model_performance`
- AI model accuracy tracking
- Prediction vs actual outcome analysis
- Model improvement metrics

### Cache Tables

#### `market_data_cache`
- Cached market data for performance
- Reduces API calls to external services
- Automatic expiration and cleanup

## 🔌 API Integration

### Backend Integration

The backend now includes a comprehensive Supabase service layer:

```python
from utils.supabase_service import supabase_service

# Get user portfolio
portfolios = supabase_service.get_user_portfolios(user_id)

# Record a trade
trade_id = supabase_service.record_trade(trade_data)

# Get trade history
trades = supabase_service.get_trade_history(portfolio_id)
```

### Key Features:

1. **Automatic Fallback**: Falls back to existing systems if Supabase is unavailable
2. **Error Handling**: Comprehensive error handling and logging
3. **Type Safety**: Full TypeScript support for frontend
4. **Real-time Updates**: WebSocket connections for live data

### API Endpoints Updated:

- `/api/portfolio/<user_id>` - Now uses Supabase
- `/api/trade/record` - Records trades in Supabase
- `/api/trade/history` - Retrieves from Supabase
- `/api/recommendations` - Stores AI recommendations

## 🎨 Frontend Integration

### TypeScript Support

The frontend includes comprehensive TypeScript interfaces:

```typescript
import { supabaseService, Portfolio, Trade } from '@/utils/supabaseClient';

// Get user portfolios
const portfolios = await supabaseService.getUserPortfolios(userId);

// Record a trade
const tradeId = await supabaseService.recordTrade(tradeData);
```

### Real-time Subscriptions

```typescript
// Subscribe to portfolio updates
const subscription = supabaseService.subscribeToPortfolioUpdates(
  portfolioId,
  (payload) => {
    console.log('Portfolio updated:', payload);
    // Update UI in real-time
  }
);
```

## ⚡ Real-time Features

### Live Portfolio Updates

Portfolio values update in real-time across all connected devices:

```typescript
// Subscribe to position changes
supabaseService.subscribeToPortfolioUpdates(portfolioId, (payload) => {
  if (payload.eventType === 'UPDATE') {
    updatePortfolioDisplay(payload.new);
  }
});
```

### Live Trade Notifications

Get instant notifications when trades are executed:

```typescript
// Subscribe to trade updates
supabaseService.subscribeToTradeUpdates(portfolioId, (payload) => {
  if (payload.eventType === 'INSERT') {
    showTradeNotification(payload.new);
  }
});
```

## 🔄 Migration Guide

### From SQLite to Supabase

1. **Export Existing Data**:
   ```bash
   # Export SQLite data
   sqlite3 data/trading_assistant.db ".dump" > backup.sql
   ```

2. **Import to Supabase**:
   - Use the Supabase dashboard
   - Or run the setup script which handles basic migration

3. **Verify Data**:
   ```bash
   # Check data integrity
   python -c "
   from utils.supabase_service import supabase_service
   portfolios = supabase_service.get_user_portfolios('default_user')
   print(f'Found {len(portfolios)} portfolios')
   "
   ```

### Data Structure Changes

| Old (SQLite) | New (Supabase) |
|---------------|----------------|
| `users` | `user_profiles` |
| `portfolios` | `portfolios` |
| `trades` | `trades` |
| `recommendations` | `ai_recommendations` |

## 🔧 Troubleshooting

### Common Issues

#### 1. Connection Errors
```bash
# Check environment variables
echo $SUPABASE_URL
echo $NEXT_PUBLIC_SUPABASE_ANON_KEY
```

#### 2. Schema Creation Failed
```bash
# Run schema manually in Supabase dashboard
# Copy content from supabase_schema.sql
```

#### 3. Real-time Not Working
```bash
# Check WebSocket connection
# Verify RLS policies are enabled
```

#### 4. Performance Issues
```bash
# Check database indexes
# Monitor query performance in Supabase dashboard
```

### Debug Commands

```bash
# Test Supabase connection
python -c "
from utils.supabase_service import supabase_service
print(f'Supabase enabled: {supabase_service.is_enabled()}')
"

# Check database tables
python -c "
from utils.supabase_service import supabase_service
if supabase_service.is_enabled():
    portfolios = supabase_service.get_user_portfolios('default_user')
    print(f'Portfolios: {len(portfolios)}')
"
```

### Logs and Monitoring

1. **Backend Logs**: Check `rl_trading_assistant.log`
2. **Supabase Dashboard**: Monitor queries and performance
3. **Frontend Console**: Check for connection errors

## 📊 Performance Monitoring

### Supabase Dashboard Features

- **Query Performance**: Monitor slow queries
- **Real-time Metrics**: Live connection counts
- **Storage Usage**: Database and file storage
- **API Usage**: Request counts and errors

### Key Metrics to Monitor

- **Response Times**: API endpoint performance
- **Error Rates**: Failed requests and timeouts
- **Connection Counts**: Active real-time subscriptions
- **Storage Growth**: Database size over time

## 🔐 Security Best Practices

### Row Level Security (RLS)

All tables have RLS enabled with policies:

```sql
-- Users can only see their own data
CREATE POLICY "Users can view own portfolios" 
ON portfolios FOR SELECT 
USING (auth.uid() = user_id);
```

### API Key Management

- **Service Role Key**: Only for backend operations
- **Anon Key**: For frontend public access
- **Environment Variables**: Never commit keys to git

### Data Validation

- **Input Validation**: Validate all user inputs
- **Type Safety**: Use TypeScript interfaces
- **Error Handling**: Comprehensive error responses

## 🚀 Next Steps

### Advanced Features

1. **Edge Functions**: Serverless functions for complex operations
2. **Storage**: File uploads for documents and images
3. **Analytics**: Advanced portfolio analytics
4. **Multi-tenancy**: Support for multiple organizations

### Scaling Considerations

1. **Database Optimization**: Indexes and query optimization
2. **Caching Strategy**: Redis integration for performance
3. **CDN**: Global content delivery
4. **Monitoring**: Advanced alerting and metrics

## 📚 Additional Resources

- [Supabase Documentation](https://supabase.com/docs)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Real-time Subscriptions](https://supabase.com/docs/guides/realtime)
- [Row Level Security](https://supabase.com/docs/guides/auth/row-level-security)

## 🤝 Support

If you encounter issues:

1. Check the troubleshooting section above
2. Review Supabase dashboard logs
3. Check the backend logs: `tail -f rl_trading_assistant.log`
4. Verify environment variables are set correctly

---

**🎉 Congratulations!** Your AI Trading Platform is now powered by Supabase, providing enterprise-grade scalability, real-time features, and robust security. 