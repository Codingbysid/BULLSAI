-- Supabase Database Schema for AI Trading Platform
-- This schema provides all necessary tables for user management, portfolio tracking, trade history, and analytics

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Users table (extends Supabase auth.users)
CREATE TABLE IF NOT EXISTS public.user_profiles (
    id UUID REFERENCES auth.users(id) ON DELETE CASCADE PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    full_name TEXT,
    username TEXT UNIQUE,
    avatar_url TEXT,
    risk_tolerance TEXT DEFAULT 'moderate' CHECK (risk_tolerance IN ('conservative', 'moderate', 'aggressive')),
    investment_goals TEXT[] DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE,
    preferences JSONB DEFAULT '{}'::jsonb
);

-- Portfolios table
CREATE TABLE IF NOT EXISTS public.portfolios (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID REFERENCES public.user_profiles(id) ON DELETE CASCADE NOT NULL,
    name TEXT NOT NULL DEFAULT 'Main Portfolio',
    description TEXT,
    initial_balance DECIMAL(15,2) DEFAULT 10000.00,
    current_balance DECIMAL(15,2) DEFAULT 10000.00,
    total_invested DECIMAL(15,2) DEFAULT 0.00,
    total_gain_loss DECIMAL(15,2) DEFAULT 0.00,
    gain_loss_percentage DECIMAL(5,2) DEFAULT 0.00,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE,
    settings JSONB DEFAULT '{}'::jsonb
);

-- Portfolio positions table
CREATE TABLE IF NOT EXISTS public.portfolio_positions (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    portfolio_id UUID REFERENCES public.portfolios(id) ON DELETE CASCADE NOT NULL,
    ticker TEXT NOT NULL,
    shares DECIMAL(10,4) NOT NULL DEFAULT 0,
    average_price DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    current_price DECIMAL(10,2) DEFAULT 0.00,
    market_value DECIMAL(15,2) DEFAULT 0.00,
    unrealized_gain_loss DECIMAL(15,2) DEFAULT 0.00,
    unrealized_gain_loss_percentage DECIMAL(5,2) DEFAULT 0.00,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(portfolio_id, ticker)
);

-- Trades table
CREATE TABLE IF NOT EXISTS public.trades (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    portfolio_id UUID REFERENCES public.portfolios(id) ON DELETE CASCADE NOT NULL,
    ticker TEXT NOT NULL,
    trade_type TEXT NOT NULL CHECK (trade_type IN ('buy', 'sell')),
    shares DECIMAL(10,4) NOT NULL,
    price_per_share DECIMAL(10,2) NOT NULL,
    total_amount DECIMAL(15,2) NOT NULL,
    commission DECIMAL(10,2) DEFAULT 0.00,
    trade_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    notes TEXT,
    ai_recommendation_id UUID,
    confidence_score DECIMAL(3,2),
    model_used TEXT,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- AI Recommendations table
CREATE TABLE IF NOT EXISTS public.ai_recommendations (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID REFERENCES public.user_profiles(id) ON DELETE CASCADE NOT NULL,
    ticker TEXT NOT NULL,
    recommendation_type TEXT NOT NULL CHECK (recommendation_type IN ('buy', 'sell', 'hold')),
    confidence_score DECIMAL(3,2) NOT NULL,
    target_price DECIMAL(10,2),
    stop_loss DECIMAL(10,2),
    reasoning TEXT,
    technical_analysis JSONB,
    sentiment_analysis JSONB,
    risk_assessment JSONB,
    model_used TEXT NOT NULL,
    model_accuracy DECIMAL(3,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE,
    is_active BOOLEAN DEFAULT TRUE,
    user_feedback TEXT,
    executed BOOLEAN DEFAULT FALSE
);

-- Market data cache table
CREATE TABLE IF NOT EXISTS public.market_data_cache (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    ticker TEXT NOT NULL,
    data_type TEXT NOT NULL CHECK (data_type IN ('quote', 'historical', 'technical', 'news')),
    data JSONB NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    UNIQUE(ticker, data_type)
);

-- User goals table
CREATE TABLE IF NOT EXISTS public.user_goals (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID REFERENCES public.user_profiles(id) ON DELETE CASCADE NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    target_amount DECIMAL(15,2),
    current_amount DECIMAL(15,2) DEFAULT 0.00,
    target_date DATE,
    goal_type TEXT CHECK (goal_type IN ('savings', 'investment', 'retirement', 'other')),
    priority TEXT DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high')),
    is_completed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Performance analytics table
CREATE TABLE IF NOT EXISTS public.performance_analytics (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID REFERENCES public.user_profiles(id) ON DELETE CASCADE NOT NULL,
    portfolio_id UUID REFERENCES public.portfolios(id) ON DELETE CASCADE NOT NULL,
    date DATE NOT NULL,
    total_value DECIMAL(15,2) NOT NULL,
    daily_return DECIMAL(5,2),
    cumulative_return DECIMAL(5,2),
    volatility DECIMAL(5,2),
    sharpe_ratio DECIMAL(5,2),
    max_drawdown DECIMAL(5,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(portfolio_id, date)
);

-- AI model performance tracking
CREATE TABLE IF NOT EXISTS public.ai_model_performance (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    model_name TEXT NOT NULL,
    ticker TEXT NOT NULL,
    prediction_type TEXT NOT NULL CHECK (prediction_type IN ('buy', 'sell', 'hold')),
    confidence_score DECIMAL(3,2) NOT NULL,
    actual_outcome TEXT,
    is_correct BOOLEAN,
    actual_return DECIMAL(5,2),
    prediction_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    outcome_date TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- User sessions and activity
CREATE TABLE IF NOT EXISTS public.user_activity (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID REFERENCES public.user_profiles(id) ON DELETE CASCADE NOT NULL,
    activity_type TEXT NOT NULL,
    description TEXT,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_portfolios_user_id ON public.portfolios(user_id);
CREATE INDEX IF NOT EXISTS idx_portfolio_positions_portfolio_id ON public.portfolio_positions(portfolio_id);
CREATE INDEX IF NOT EXISTS idx_trades_portfolio_id ON public.trades(portfolio_id);
CREATE INDEX IF NOT EXISTS idx_trades_ticker ON public.trades(ticker);
CREATE INDEX IF NOT EXISTS idx_trades_trade_date ON public.trades(trade_date);
CREATE INDEX IF NOT EXISTS idx_ai_recommendations_user_id ON public.ai_recommendations(user_id);
CREATE INDEX IF NOT EXISTS idx_ai_recommendations_ticker ON public.ai_recommendations(ticker);
CREATE INDEX IF NOT EXISTS idx_market_data_cache_ticker ON public.market_data_cache(ticker);
CREATE INDEX IF NOT EXISTS idx_market_data_cache_expires ON public.market_data_cache(expires_at);
CREATE INDEX IF NOT EXISTS idx_performance_analytics_portfolio_id ON public.performance_analytics(portfolio_id);
CREATE INDEX IF NOT EXISTS idx_performance_analytics_date ON public.performance_analytics(date);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Add updated_at triggers
CREATE TRIGGER update_user_profiles_updated_at BEFORE UPDATE ON public.user_profiles FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_portfolios_updated_at BEFORE UPDATE ON public.portfolios FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_portfolio_positions_updated_at BEFORE UPDATE ON public.portfolio_positions FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_user_goals_updated_at BEFORE UPDATE ON public.user_goals FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Row Level Security (RLS) policies
ALTER TABLE public.user_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.portfolios ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.portfolio_positions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.trades ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.ai_recommendations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_goals ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.performance_analytics ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_activity ENABLE ROW LEVEL SECURITY;

-- RLS Policies for user_profiles
CREATE POLICY "Users can view own profile" ON public.user_profiles FOR SELECT USING (auth.uid() = id);
CREATE POLICY "Users can update own profile" ON public.user_profiles FOR UPDATE USING (auth.uid() = id);
CREATE POLICY "Users can insert own profile" ON public.user_profiles FOR INSERT WITH CHECK (auth.uid() = id);

-- RLS Policies for portfolios
CREATE POLICY "Users can view own portfolios" ON public.portfolios FOR SELECT USING (auth.uid() = user_id);
CREATE POLICY "Users can insert own portfolios" ON public.portfolios FOR INSERT WITH CHECK (auth.uid() = user_id);
CREATE POLICY "Users can update own portfolios" ON public.portfolios FOR UPDATE USING (auth.uid() = user_id);
CREATE POLICY "Users can delete own portfolios" ON public.portfolios FOR DELETE USING (auth.uid() = user_id);

-- RLS Policies for portfolio_positions
CREATE POLICY "Users can view own positions" ON public.portfolio_positions FOR SELECT USING (
    EXISTS (SELECT 1 FROM public.portfolios WHERE id = portfolio_positions.portfolio_id AND user_id = auth.uid())
);
CREATE POLICY "Users can insert own positions" ON public.portfolio_positions FOR INSERT WITH CHECK (
    EXISTS (SELECT 1 FROM public.portfolios WHERE id = portfolio_positions.portfolio_id AND user_id = auth.uid())
);
CREATE POLICY "Users can update own positions" ON public.portfolio_positions FOR UPDATE USING (
    EXISTS (SELECT 1 FROM public.portfolios WHERE id = portfolio_positions.portfolio_id AND user_id = auth.uid())
);
CREATE POLICY "Users can delete own positions" ON public.portfolio_positions FOR DELETE USING (
    EXISTS (SELECT 1 FROM public.portfolios WHERE id = portfolio_positions.portfolio_id AND user_id = auth.uid())
);

-- RLS Policies for trades
CREATE POLICY "Users can view own trades" ON public.trades FOR SELECT USING (
    EXISTS (SELECT 1 FROM public.portfolios WHERE id = trades.portfolio_id AND user_id = auth.uid())
);
CREATE POLICY "Users can insert own trades" ON public.trades FOR INSERT WITH CHECK (
    EXISTS (SELECT 1 FROM public.portfolios WHERE id = trades.portfolio_id AND user_id = auth.uid())
);
CREATE POLICY "Users can update own trades" ON public.trades FOR UPDATE USING (
    EXISTS (SELECT 1 FROM public.portfolios WHERE id = trades.portfolio_id AND user_id = auth.uid())
);

-- RLS Policies for ai_recommendations
CREATE POLICY "Users can view own recommendations" ON public.ai_recommendations FOR SELECT USING (auth.uid() = user_id);
CREATE POLICY "Users can insert own recommendations" ON public.ai_recommendations FOR INSERT WITH CHECK (auth.uid() = user_id);
CREATE POLICY "Users can update own recommendations" ON public.ai_recommendations FOR UPDATE USING (auth.uid() = user_id);

-- RLS Policies for user_goals
CREATE POLICY "Users can view own goals" ON public.user_goals FOR SELECT USING (auth.uid() = user_id);
CREATE POLICY "Users can insert own goals" ON public.user_goals FOR INSERT WITH CHECK (auth.uid() = user_id);
CREATE POLICY "Users can update own goals" ON public.user_goals FOR UPDATE USING (auth.uid() = user_id);
CREATE POLICY "Users can delete own goals" ON public.user_goals FOR DELETE USING (auth.uid() = user_id);

-- RLS Policies for performance_analytics
CREATE POLICY "Users can view own analytics" ON public.performance_analytics FOR SELECT USING (auth.uid() = user_id);
CREATE POLICY "Users can insert own analytics" ON public.performance_analytics FOR INSERT WITH CHECK (auth.uid() = user_id);

-- RLS Policies for user_activity
CREATE POLICY "Users can view own activity" ON public.user_activity FOR SELECT USING (auth.uid() = user_id);
CREATE POLICY "Users can insert own activity" ON public.user_activity FOR INSERT WITH CHECK (auth.uid() = user_id);

-- Function to handle new user registration
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO public.user_profiles (id, email, full_name)
    VALUES (NEW.id, NEW.email, NEW.raw_user_meta_data->>'full_name');
    
    -- Create default portfolio for new user
    INSERT INTO public.portfolios (user_id, name, description)
    VALUES (NEW.id, 'Main Portfolio', 'Your primary investment portfolio');
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Trigger for new user registration
CREATE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();

-- Function to calculate portfolio performance
CREATE OR REPLACE FUNCTION public.calculate_portfolio_performance(portfolio_uuid UUID)
RETURNS TABLE (
    total_value DECIMAL(15,2),
    total_invested DECIMAL(15,2),
    total_gain_loss DECIMAL(15,2),
    gain_loss_percentage DECIMAL(5,2)
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COALESCE(SUM(pp.market_value), 0) + p.current_balance as total_value,
        p.total_invested,
        COALESCE(SUM(pp.market_value), 0) + p.current_balance - p.initial_balance as total_gain_loss,
        CASE 
            WHEN p.initial_balance > 0 THEN 
                ((COALESCE(SUM(pp.market_value), 0) + p.current_balance - p.initial_balance) / p.initial_balance * 100)
            ELSE 0 
        END as gain_loss_percentage
    FROM public.portfolios p
    LEFT JOIN public.portfolio_positions pp ON p.id = pp.portfolio_id
    WHERE p.id = portfolio_uuid
    GROUP BY p.id, p.initial_balance, p.current_balance, p.total_invested;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER; 