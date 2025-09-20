import { createClient } from '@supabase/supabase-js';

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL!;
const supabaseAnonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!;

export const supabase = createClient(supabaseUrl, supabaseAnonKey);

// Database types for TypeScript
export interface UserProfile {
  id: string;
  email: string;
  full_name?: string;
  username?: string;
  avatar_url?: string;
  risk_tolerance: 'conservative' | 'moderate' | 'aggressive';
  investment_goals: string[];
  created_at: string;
  updated_at: string;
  is_active: boolean;
  preferences: Record<string, any>;
}

export interface Portfolio {
  id: string;
  user_id: string;
  name: string;
  description?: string;
  initial_balance: number;
  current_balance: number;
  total_invested: number;
  total_gain_loss: number;
  gain_loss_percentage: number;
  created_at: string;
  updated_at: string;
  is_active: boolean;
  settings: Record<string, any>;
}

export interface PortfolioPosition {
  id: string;
  portfolio_id: string;
  ticker: string;
  shares: number;
  average_price: number;
  current_price: number;
  market_value: number;
  unrealized_gain_loss: number;
  unrealized_gain_loss_percentage: number;
  created_at: string;
  updated_at: string;
}

export interface Trade {
  id: string;
  portfolio_id: string;
  ticker: string;
  trade_type: 'buy' | 'sell';
  shares: number;
  price_per_share: number;
  total_amount: number;
  commission: number;
  trade_date: string;
  created_at: string;
  notes?: string;
  ai_recommendation_id?: string;
  confidence_score?: number;
  model_used?: string;
  metadata: Record<string, any>;
}

export interface AIRecommendation {
  id: string;
  user_id: string;
  ticker: string;
  recommendation_type: 'buy' | 'sell' | 'hold';
  confidence_score: number;
  target_price?: number;
  stop_loss?: number;
  reasoning?: string;
  technical_analysis?: Record<string, any>;
  sentiment_analysis?: Record<string, any>;
  risk_assessment?: Record<string, any>;
  model_used: string;
  model_accuracy?: number;
  created_at: string;
  expires_at?: string;
  is_active: boolean;
  user_feedback?: string;
  executed: boolean;
}

export interface UserGoal {
  id: string;
  user_id: string;
  title: string;
  description?: string;
  target_amount?: number;
  current_amount: number;
  target_date?: string;
  goal_type?: 'savings' | 'investment' | 'retirement' | 'other';
  priority: 'low' | 'medium' | 'high';
  is_completed: boolean;
  created_at: string;
  updated_at: string;
}

export interface PerformanceAnalytics {
  id: string;
  user_id: string;
  portfolio_id: string;
  date: string;
  total_value: number;
  daily_return?: number;
  cumulative_return?: number;
  volatility?: number;
  sharpe_ratio?: number;
  max_drawdown?: number;
  created_at: string;
}

// Supabase service functions
export class SupabaseService {
  private supabase = supabase;

  // User Management
  async getUserProfile(userId: string): Promise<UserProfile | null> {
    try {
      const { data, error } = await this.supabase
        .from('user_profiles')
        .select('*')
        .eq('id', userId)
        .single();

      if (error) throw error;
      return data;
    } catch (error) {
      console.error('Error getting user profile:', error);
      return null;
    }
  }

  async updateUserProfile(userId: string, updates: Partial<UserProfile>): Promise<boolean> {
    try {
      const { error } = await this.supabase
        .from('user_profiles')
        .update(updates)
        .eq('id', userId);

      if (error) throw error;
      return true;
    } catch (error) {
      console.error('Error updating user profile:', error);
      return false;
    }
  }

  // Portfolio Management
  async getUserPortfolios(userId: string): Promise<Portfolio[]> {
    try {
      const { data, error } = await this.supabase
        .from('portfolios')
        .select('*')
        .eq('user_id', userId)
        .eq('is_active', true);

      if (error) throw error;
      return data || [];
    } catch (error) {
      console.error('Error getting user portfolios:', error);
      return [];
    }
  }

  async getPortfolioPositions(portfolioId: string): Promise<PortfolioPosition[]> {
    try {
      const { data, error } = await this.supabase
        .from('portfolio_positions')
        .select('*')
        .eq('portfolio_id', portfolioId);

      if (error) throw error;
      return data || [];
    } catch (error) {
      console.error('Error getting portfolio positions:', error);
      return [];
    }
  }

  async updatePosition(portfolioId: string, ticker: string, updates: Partial<PortfolioPosition>): Promise<boolean> {
    try {
      const { error } = await this.supabase
        .from('portfolio_positions')
        .upsert({
          portfolio_id: portfolioId,
          ticker,
          ...updates,
          updated_at: new Date().toISOString()
        });

      if (error) throw error;
      return true;
    } catch (error) {
      console.error('Error updating position:', error);
      return false;
    }
  }

  // Trade Management
  async recordTrade(tradeData: Omit<Trade, 'id' | 'created_at'>): Promise<string | null> {
    try {
      const { data, error } = await this.supabase
        .from('trades')
        .insert({
          ...tradeData,
          id: crypto.randomUUID(),
          created_at: new Date().toISOString()
        })
        .select('id')
        .single();

      if (error) throw error;
      return data?.id || null;
    } catch (error) {
      console.error('Error recording trade:', error);
      return null;
    }
  }

  async getTradeHistory(portfolioId: string, limit: number = 50): Promise<Trade[]> {
    try {
      const { data, error } = await this.supabase
        .from('trades')
        .select('*')
        .eq('portfolio_id', portfolioId)
        .order('trade_date', { ascending: false })
        .limit(limit);

      if (error) throw error;
      return data || [];
    } catch (error) {
      console.error('Error getting trade history:', error);
      return [];
    }
  }

  // AI Recommendations
  async saveRecommendation(recommendationData: Omit<AIRecommendation, 'id' | 'created_at'>): Promise<string | null> {
    try {
      const { data, error } = await this.supabase
        .from('ai_recommendations')
        .insert({
          ...recommendationData,
          id: crypto.randomUUID(),
          created_at: new Date().toISOString()
        })
        .select('id')
        .single();

      if (error) throw error;
      return data?.id || null;
    } catch (error) {
      console.error('Error saving recommendation:', error);
      return null;
    }
  }

  async getUserRecommendations(userId: string, limit: number = 20): Promise<AIRecommendation[]> {
    try {
      const { data, error } = await this.supabase
        .from('ai_recommendations')
        .select('*')
        .eq('user_id', userId)
        .eq('is_active', true)
        .order('created_at', { ascending: false })
        .limit(limit);

      if (error) throw error;
      return data || [];
    } catch (error) {
      console.error('Error getting user recommendations:', error);
      return [];
    }
  }

  // User Goals
  async createUserGoal(userId: string, goalData: Omit<UserGoal, 'id' | 'user_id' | 'created_at' | 'updated_at'>): Promise<string | null> {
    try {
      const { data, error } = await this.supabase
        .from('user_goals')
        .insert({
          ...goalData,
          user_id: userId,
          id: crypto.randomUUID(),
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString()
        })
        .select('id')
        .single();

      if (error) throw error;
      return data?.id || null;
    } catch (error) {
      console.error('Error creating user goal:', error);
      return null;
    }
  }

  async getUserGoals(userId: string): Promise<UserGoal[]> {
    try {
      const { data, error } = await this.supabase
        .from('user_goals')
        .select('*')
        .eq('user_id', userId)
        .order('created_at', { ascending: false });

      if (error) throw error;
      return data || [];
    } catch (error) {
      console.error('Error getting user goals:', error);
      return [];
    }
  }

  async updateUserGoal(goalId: string, updates: Partial<UserGoal>): Promise<boolean> {
    try {
      const { error } = await this.supabase
        .from('user_goals')
        .update({
          ...updates,
          updated_at: new Date().toISOString()
        })
        .eq('id', goalId);

      if (error) throw error;
      return true;
    } catch (error) {
      console.error('Error updating user goal:', error);
      return false;
    }
  }

  async deleteUserGoal(goalId: string): Promise<boolean> {
    try {
      const { error } = await this.supabase
        .from('user_goals')
        .delete()
        .eq('id', goalId);

      if (error) throw error;
      return true;
    } catch (error) {
      console.error('Error deleting user goal:', error);
      return false;
    }
  }

  // Performance Analytics
  async getPortfolioAnalytics(portfolioId: string, days: number = 30): Promise<PerformanceAnalytics[]> {
    try {
      const startDate = new Date();
      startDate.setDate(startDate.getDate() - days);

      const { data, error } = await this.supabase
        .from('performance_analytics')
        .select('*')
        .eq('portfolio_id', portfolioId)
        .gte('date', startDate.toISOString().split('T')[0])
        .order('date', { ascending: false });

      if (error) throw error;
      return data || [];
    } catch (error) {
      console.error('Error getting portfolio analytics:', error);
      return [];
    }
  }

  // Real-time subscriptions
  subscribeToPortfolioUpdates(portfolioId: string, callback: (payload: any) => void) {
    return this.supabase
      .channel(`portfolio:${portfolioId}`)
      .on('postgres_changes', {
        event: '*',
        schema: 'public',
        table: 'portfolio_positions',
        filter: `portfolio_id=eq.${portfolioId}`
      }, callback)
      .subscribe();
  }

  subscribeToTradeUpdates(portfolioId: string, callback: (payload: any) => void) {
    return this.supabase
      .channel(`trades:${portfolioId}`)
      .on('postgres_changes', {
        event: '*',
        schema: 'public',
        table: 'trades',
        filter: `portfolio_id=eq.${portfolioId}`
      }, callback)
      .subscribe();
  }
}

// Export singleton instance
export const supabaseService = new SupabaseService(); 