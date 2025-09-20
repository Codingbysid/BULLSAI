-- User Profiles Table Schema for AI Investment Assistant
-- This table stores user investment preferences for personalized recommendations

-- Create user_profiles table
CREATE TABLE IF NOT EXISTS user_profiles (
    user_id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    investment_goal TEXT NOT NULL CHECK (investment_goal IN ('Long-Term Growth', 'Capital Preservation', 'Short-Term Gains', 'Income Generation')),
    risk_tolerance TEXT NOT NULL CHECK (risk_tolerance IN ('Low', 'Medium', 'High')),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create index for faster lookups
CREATE INDEX IF NOT EXISTS idx_user_profiles_user_id ON user_profiles(user_id);

-- Create trigger to automatically update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_user_profiles_updated_at 
    BEFORE UPDATE ON user_profiles 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Enable Row Level Security (RLS)
ALTER TABLE user_profiles ENABLE ROW LEVEL SECURITY;

-- Create RLS policies
-- Users can only access their own profile
CREATE POLICY "Users can view own profile" ON user_profiles
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own profile" ON user_profiles
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own profile" ON user_profiles
    FOR UPDATE USING (auth.uid() = user_id);

-- Insert some sample data for testing (optional)
-- INSERT INTO user_profiles (user_id, investment_goal, risk_tolerance) 
-- VALUES 
--     ('00000000-0000-0000-0000-000000000001', 'Long-Term Growth', 'Medium'),
--     ('00000000-0000-0000-0000-000000000002', 'Capital Preservation', 'Low'),
--     ('00000000-0000-0000-0000-000000000003', 'Short-Term Gains', 'High'); 