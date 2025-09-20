// API client for communicating with the Flask backend
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'https://trading-production-7500.up.railway.app/api';

// Security utilities
import { InputValidator } from '@/components/security/InputValidator'
import { XSSProtection } from '@/components/security/XSSProtection'

// Types for API responses
export interface Portfolio {
  total_value: number;
  cash: number;
  invested_capital: number;
  last_updated?: string;
}

export interface Position {
  ticker: string;
  shares: number;
  avg_price: number;
  current_price: number;
  market_value: number;
  unrealized_pnl: number;
  unrealized_pnl_percent: number;
}

export interface Performance {
  total_return: number;
  total_return_percent: number;
  sharpe_ratio: number;
  max_drawdown: number;
  volatility: number;
}

export interface Recommendation {
  id: string;
  ticker: string;
  action: 'buy' | 'sell' | 'hold';
  confidence: number;
  reasoning: string;
  risk_level: 'low' | 'medium' | 'high';
  target_price?: number;
  stop_loss?: number;
  timestamp: string;
}

export interface Profile {
  user_id: string;
  name: string;
  email: string;
  risk_tolerance: 'low' | 'medium' | 'high';
  investment_goals: string[];
  preferred_sectors: string[];
}

export interface UserProfile {
  risk_tolerance: string;
  investment_goal: string;
  profile_complete: boolean;
  created_at?: string;
  updated_at?: string;
}

export interface ProfileResponse {
  success: boolean;
  profile: UserProfile;
  message?: string;
  error?: string;
}

export interface DashboardData {
  portfolio: Portfolio;
  positions: Position[];
  performance: Performance;
  recommendations: Recommendation[];
  profile: Profile;
}

export interface StockQuote {
  ticker: string;
  price: number;
  change: number;
  change_percent: string;
  volume: number;
  data_source: string;
}

export interface SupportedTickerAnalysis {
  ticker: string;
  recommendation: 'BUY' | 'SELL' | 'HOLD';
  confidence: number;
  reasoning: string;
  risk_level: 'low' | 'medium' | 'high';
  current_price: number;
  price_change: number;
  price_change_percent: string;
  volume: number;
  timestamp: string;
  model_breakdown: {
    kaggle_ensemble?: any;
    rl_agent?: any;
    quantitative?: any;
    mathematical?: any;
    sentiment?: any;
    event?: any;
  };
  ensemble_agreement: number;
  models_used: string[];
  target_accuracy: number;
  error?: string;
}

export interface SupportedTickersResponse {
  status: string;
  data: Record<string, SupportedTickerAnalysis>;
  timestamp: string;
  supported_tickers: string[];
  model_info: {
    kaggle_ensemble_available: boolean;
    target_accuracy: number;
    models_loaded: number;
  };
}

// Security-enhanced API client class
class SecureApiClient {
  private baseUrl: string;
  private inputValidator: InputValidator;
  private xssProtection: XSSProtection;
  private requestCount: Map<string, { count: number; lastRequest: number }> = new Map();
  private readonly maxRequestsPerMinute = 60;

  constructor(baseUrl: string = API_BASE_URL) {
    this.baseUrl = baseUrl;
    this.inputValidator = new InputValidator();
    this.xssProtection = new XSSProtection();
  }

  private validateAndSanitizeInput(input: string, type: 'text' | 'email' | 'number' | 'ticker'): string {
    // Check for XSS first
    if (this.xssProtection.detect(input)) {
      throw new Error('Potentially malicious input detected');
    }

    // Validate and sanitize
    const { isValid, sanitized } = this.inputValidator.validateAndSanitize(input, type);
    if (!isValid) {
      throw new Error(`Invalid input for type: ${type}`);
    }

    return sanitized;
  }

  private checkRateLimit(endpoint: string): boolean {
    const now = Date.now();
    const key = `${endpoint}_${now - (now % 60000)}`; // Round to minute
    const current = this.requestCount.get(key) || { count: 0, lastRequest: now };

    if (now - current.lastRequest > 60000) {
      // Reset if more than a minute has passed
      current.count = 0;
    }

    if (current.count >= this.maxRequestsPerMinute) {
      return false;
    }

    current.count++;
    current.lastRequest = now;
    this.requestCount.set(key, current);
    return true;
  }

  private async secureRequest<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    // Rate limiting check
    if (!this.checkRateLimit(endpoint)) {
      throw new Error('Rate limit exceeded. Please try again later.');
    }

    // Sanitize URL
    const sanitizedEndpoint = this.xssProtection.sanitizeForURL(endpoint);
    const url = `${this.baseUrl}${sanitizedEndpoint}`;

    // Validate URL
    try {
      new URL(url);
    } catch {
      throw new Error('Invalid URL');
    }

    // Prepare headers with security measures
    const secureHeaders = {
      'Content-Type': 'application/json',
      'X-Requested-With': 'XMLHttpRequest',
      'X-Content-Type-Options': 'nosniff',
      ...options.headers,
    };

    // Sanitize request body if present
    let sanitizedBody = options.body;
    if (options.body && typeof options.body === 'string') {
      try {
        const parsed = JSON.parse(options.body);
        const sanitized = this.sanitizeRequestBody(parsed);
        sanitizedBody = JSON.stringify(sanitized);
      } catch {
        throw new Error('Invalid request body format');
      }
    }

    try {
      const response = await fetch(url, {
        ...options,
        headers: secureHeaders,
        body: sanitizedBody,
      });

      // Security checks on response
      this.validateResponse(response);

      if (!response.ok) {
        throw new Error(`API request failed: ${response.status} ${response.statusText}`);
      }

      const data = await response.json();
      
      // Validate response data
      this.validateResponseData(data);

      return data;
    } catch (error) {
      // Log security events
      if (error instanceof Error && error.message.includes('malicious')) {
        console.error('Security violation detected:', error.message);
      }
      throw error;
    }
  }

  private sanitizeRequestBody(body: any): any {
    if (typeof body === 'string') {
      return this.xssProtection.sanitize(body);
    }
    
    if (typeof body === 'object' && body !== null) {
      const sanitized: any = {};
      for (const [key, value] of Object.entries(body)) {
        const sanitizedKey = this.xssProtection.sanitizeForAttribute(key);
        if (typeof value === 'string') {
          sanitized[sanitizedKey] = this.xssProtection.sanitize(value);
        } else if (typeof value === 'object') {
          sanitized[sanitizedKey] = this.sanitizeRequestBody(value);
        } else {
          sanitized[sanitizedKey] = value;
        }
      }
      return sanitized;
    }
    
    return body;
  }

  private validateResponse(response: Response): void {
    // Check for suspicious headers
    const suspiciousHeaders = ['x-powered-by', 'server'];
    for (const header of suspiciousHeaders) {
      if (response.headers.get(header)) {
        console.warn(`Suspicious response header detected: ${header}`);
      }
    }

    // Check content type
    const contentType = response.headers.get('content-type');
    if (contentType && !contentType.includes('application/json')) {
      console.warn('Unexpected content type:', contentType);
    }
  }

  private validateResponseData(data: any): void {
    // Basic validation of response structure
    if (data && typeof data === 'object') {
      // Check for suspicious properties
      const suspiciousProps = ['__proto__', 'constructor', 'prototype'];
      for (const prop of suspiciousProps) {
        if (prop in data) {
          console.warn(`Suspicious property in response: ${prop}`);
        }
      }
    }
  }

  // Dashboard data
  async getDashboardData(userId: string): Promise<DashboardData> {
    const sanitizedUserId = this.validateAndSanitizeInput(userId, 'text');
    return this.secureRequest<DashboardData>(`/dashboard/${sanitizedUserId}`);
  }

  // Portfolio data
  async getPortfolio(userId: string): Promise<Portfolio> {
    const sanitizedUserId = this.validateAndSanitizeInput(userId, 'text');
    return this.secureRequest<Portfolio>(`/portfolio/${sanitizedUserId}`);
  }

  async getPositions(userId: string): Promise<Position[]> {
    const sanitizedUserId = this.validateAndSanitizeInput(userId, 'text');
    return this.secureRequest<Position[]>(`/portfolio/${sanitizedUserId}/positions`);
  }

  async getPerformance(userId: string): Promise<Performance> {
    const sanitizedUserId = this.validateAndSanitizeInput(userId, 'text');
    return this.secureRequest<Performance>(`/portfolio/${sanitizedUserId}/performance`);
  }

  // Stock data
  async getStockQuote(ticker: string): Promise<StockQuote> {
    const sanitizedTicker = this.validateAndSanitizeInput(ticker, 'ticker');
    return this.secureRequest<StockQuote>(`/stocks/${sanitizedTicker}/quote`);
  }

  async getStockData(ticker: string): Promise<any> {
    const sanitizedTicker = this.validateAndSanitizeInput(ticker, 'ticker');
    return this.secureRequest<any>(`/stocks/${sanitizedTicker}/data`);
  }

  // Recommendations
  async getRecommendations(): Promise<Recommendation[]> {
    return this.secureRequest<Recommendation[]>('/recommendations/pending');
  }

  async acceptRecommendation(recommendationId: string, userId: string): Promise<void> {
    const sanitizedRecommendationId = this.validateAndSanitizeInput(recommendationId, 'text');
    const sanitizedUserId = this.validateAndSanitizeInput(userId, 'text');
    
    await this.secureRequest(`/recommendations/${sanitizedRecommendationId}/accept`, {
      method: 'POST',
      body: JSON.stringify({ user_id: sanitizedUserId }),
    });
  }

  async rejectRecommendation(recommendationId: string, userId: string): Promise<void> {
    const sanitizedRecommendationId = this.validateAndSanitizeInput(recommendationId, 'text');
    const sanitizedUserId = this.validateAndSanitizeInput(userId, 'text');
    
    await this.secureRequest(`/recommendations/${sanitizedRecommendationId}/reject`, {
      method: 'POST',
      body: JSON.stringify({ user_id: sanitizedUserId }),
    });
  }

  async submitFeedback(recommendationId: string, userId: string, feedback: {
    rating: number;
    comments?: string;
    profit_loss?: number;
  }): Promise<void> {
    const sanitizedRecommendationId = this.validateAndSanitizeInput(recommendationId, 'text');
    const sanitizedUserId = this.validateAndSanitizeInput(userId, 'text');
    const sanitizedComments = feedback.comments ? this.validateAndSanitizeInput(feedback.comments, 'text') : undefined;
    
    await this.secureRequest(`/recommendations/${sanitizedRecommendationId}/feedback`, {
      method: 'POST',
      body: JSON.stringify({
        user_id: sanitizedUserId,
        rating: feedback.rating,
        comments: sanitizedComments,
        profit_loss: feedback.profit_loss,
      }),
    });
  }

  // Profile
  async getProfile(userId: string): Promise<Profile> {
    const sanitizedUserId = this.validateAndSanitizeInput(userId, 'text');
    return this.secureRequest<Profile>(`/profiles/${sanitizedUserId}`);
  }

  async updateProfile(userId: string, profile: Partial<Profile>): Promise<void> {
    const sanitizedUserId = this.validateAndSanitizeInput(userId, 'text');
    
    // Sanitize profile data
    const sanitizedProfile = {
      ...profile,
      name: profile.name ? this.validateAndSanitizeInput(profile.name, 'text') : undefined,
      email: profile.email ? this.validateAndSanitizeInput(profile.email, 'email') : undefined,
    };
    
    await this.secureRequest(`/profiles/${sanitizedUserId}`, {
      method: 'PUT',
      body: JSON.stringify(sanitizedProfile),
    });
  }

  // Health check
  async healthCheck(): Promise<any> {
    return this.secureRequest<any>('/health');
  }

  // Supported tickers analysis
  async getSupportedTickersAnalysis(): Promise<SupportedTickersResponse> {
    return this.secureRequest<SupportedTickersResponse>('/analysis/supported-tickers');
  }

  // Generate recommendations
  async generateRecommendations(userId: string, tickers: string[]): Promise<any> {
    const sanitizedUserId = this.validateAndSanitizeInput(userId, 'text');
    const sanitizedTickers = tickers.map(ticker => this.validateAndSanitizeInput(ticker, 'ticker'));
    
    return this.secureRequest('/recommendations/generate', {
      method: 'POST',
      body: JSON.stringify({
        user_id: sanitizedUserId,
        tickers: sanitizedTickers,
      }),
    });
  }

  // User Profile API Methods
  async getUserProfile(userId: string): Promise<ProfileResponse> {
    const sanitizedUserId = this.validateAndSanitizeInput(userId, 'text');
    
    return this.secureRequest(`/profile?user_id=${sanitizedUserId}`, {
      method: 'GET'
    });
  }

  async createUserProfile(profileData: {
    user_id: string;
    investment_goal: string;
    risk_tolerance: string;
  }): Promise<ProfileResponse> {
    const sanitizedData = {
      user_id: this.validateAndSanitizeInput(profileData.user_id, 'text'),
      investment_goal: this.validateAndSanitizeInput(profileData.investment_goal, 'text'),
      risk_tolerance: this.validateAndSanitizeInput(profileData.risk_tolerance, 'text')
    };
    
    return this.secureRequest('/profile', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(sanitizedData)
    });
  }

  async updateUserProfile(profileData: {
    user_id: string;
    investment_goal: string;
    risk_tolerance: string;
  }): Promise<ProfileResponse> {
    const sanitizedData = {
      user_id: this.validateAndSanitizeInput(profileData.user_id, 'text'),
      investment_goal: this.validateAndSanitizeInput(profileData.investment_goal, 'text'),
      risk_tolerance: this.validateAndSanitizeInput(profileData.risk_tolerance, 'text')
    };
    
    return this.secureRequest('/profile', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(sanitizedData)
    });
  }
}

// Export singleton instance
export const apiClient = new SecureApiClient();