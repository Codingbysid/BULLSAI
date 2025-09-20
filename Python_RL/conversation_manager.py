"""
Enhanced Conversation Manager
Advanced NLP-based conversation understanding, memory, and conversation flow
"""

import re
import json
import spacy
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import google.generativeai as genai
from utils.logger import get_logger

@dataclass
class Interaction:
    timestamp: datetime
    interaction_type: str
    content: Dict
    context: Optional[Dict] = None

class EnhancedConversationManager:
    """Advanced conversation manager with NLP capabilities"""
    
    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.interactions: List[Interaction] = []
        self.user_profile = {
            'preferences': {},
            'trading_style': 'unknown',
            'experience_level': 'unknown',
            'success_patterns': [],
            'risk_tolerance': 'moderate',
            'investment_goals': []
        }
        self.logger = get_logger(__name__)
        
        # Initialize NLP components
        self._setup_nlp_components()
        
        # Advanced intent patterns
        self.intent_patterns = {
            'trade_execution': [
                'buy', 'sell', 'purchase', 'trade', 'execute', 'order',
                'invest', 'divest', 'liquidate', 'acquire', 'dispose'
            ],
            'portfolio_management': [
                'portfolio', 'holdings', 'positions', 'balance', 'allocation',
                'rebalance', 'diversify', 'consolidate', 'review'
            ],
            'market_analysis': [
                'analyze', 'research', 'evaluate', 'assess', 'examine',
                'study', 'investigate', 'review', 'compare'
            ],
            'performance_tracking': [
                'performance', 'returns', 'profit', 'loss', 'gain',
                'track', 'monitor', 'measure', 'evaluate'
            ],
            'risk_management': [
                'risk', 'volatility', 'exposure', 'hedge', 'protect',
                'safeguard', 'mitigate', 'manage'
            ],
            'backtesting': [
                'backtest', 'backtesting', 'historical', 'simulate', 'test strategy',
                'paper trade', 'simulation', 'historical performance', 'strategy test',
                'what if', 'how would', 'past performance', 'historical analysis'
            ]
        }
        
        # Entity types for extraction
        self.entity_types = {
            'TICKER': ['AAPL', 'TSLA', 'MSFT', 'GOOGL', 'HIMS', 'LMT', 'NOC', 'TEM', 'BA'],
            'AMOUNT': ['dollars', 'shares', 'percent', 'percentage'],
            'ACTION': ['buy', 'sell', 'hold', 'increase', 'decrease'],
            'TIME': ['today', 'tomorrow', 'next week', 'month', 'year', 'last year', 'past year', 'previous year'],
            'DATE_RANGE': ['last month', 'last quarter', 'last 6 months', 'last year', 'past 30 days', 'past 90 days'],
            'STRATEGY': ['momentum', 'mean reversion', 'trend following', 'value', 'growth', 'dividend', 'technical']
        }
        
        self.logger.info("Enhanced Conversation Manager initialized with NLP capabilities")

    def _setup_nlp_components(self):
        """Initialize NLP components with error handling"""
        
        # spaCy for text processing
        try:
            self.nlp = spacy.load("en_core_web_sm")
            self.logger.info("spaCy model loaded successfully")
        except OSError:
            try:
                # Try to download the model
                import subprocess
                subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"], check=True)
                self.nlp = spacy.load("en_core_web_sm")
                self.logger.info("spaCy model downloaded and loaded successfully")
            except Exception as e:
                self.logger.warning(f"Failed to load spaCy model: {str(e)}")
                self.nlp = None
        
        # Sentiment analysis pipeline
        try:
            self.sentiment_analyzer = pipeline("sentiment-analysis", model="cardiffnlp/twitter-roberta-base-sentiment-latest")
            self.logger.info("Sentiment analysis pipeline loaded successfully")
        except Exception as e:
            self.logger.warning(f"Failed to load sentiment analysis pipeline: {str(e)}")
            self.sentiment_analyzer = None
        
        # Google Gemini for advanced NLP
        self.gemini_api_key = getattr(self.config, 'gemini_api_key', None)
        if self.gemini_api_key and self.gemini_api_key != 'your_gemini_api_key':
            try:
                genai.configure(api_key=self.gemini_api_key)
                self.gemini_model = genai.GenerativeModel('gemini-1.5-pro')
                self.logger.info("Google Gemini client initialized successfully")
            except Exception as e:
                self.logger.warning(f"Failed to initialize Google Gemini client: {str(e)}")
                self.gemini_model = None
        else:
            self.logger.warning("Google Gemini API key not configured")
            self.gemini_model = None

    def add_interaction(self, interaction_type: str, content: Dict, context: Optional[Dict] = None):
        """Add new interaction to conversation history with enhanced context"""
        
        # For recommendation interactions, store state vectors for each ticker
        if interaction_type == 'recommendation' and 'recommendations' in content:
            ticker_states = {}
            for ticker, rec_data in content['recommendations'].items():
                if 'state_vector' in rec_data:
                    ticker_states[f"{ticker}_state"] = rec_data['state_vector']
            
            # Add state vectors to context
            if context is None:
                context = {}
            context.update(ticker_states)
        
        # Enhanced context extraction
        if context is None:
            context = {}
        
        # Extract user sentiment and intent from content
        if 'user_message' in content:
            user_message = content['user_message']
            sentiment = self._analyze_sentiment(user_message)
            intent = self._extract_intent(user_message)
            entities = self._extract_entities(user_message)
            
            context.update({
                'user_sentiment': sentiment,
                'user_intent': intent,
                'extracted_entities': entities
            })
        
        interaction = Interaction(
            timestamp=datetime.now(),
            interaction_type=interaction_type,
            content=content,
            context=context
        )
        
        self.interactions.append(interaction)
        self.logger.debug(f"Added interaction: {interaction_type}")
        
        # Update user profile based on interaction
        self._update_user_profile(interaction)

    def parse_trade_feedback(self, feedback_text: str) -> List[Dict]:
        """Parse natural language trade feedback using advanced NLP"""
        
        if not feedback_text or not feedback_text.strip():
            return []
        
        trades = []
        feedback_text = feedback_text.lower().strip()
        
        # Use spaCy for advanced parsing
        if self.nlp:
            trades.extend(self._parse_with_spacy(feedback_text))
        
        # Use Gemini for complex parsing if available
        if self.gemini_model:
            try:
                gemini_trades = self._parse_with_gemini(feedback_text)
                trades.extend(gemini_trades)
            except Exception as e:
                self.logger.warning(f"Gemini parsing failed: {str(e)}")
        
        # Fallback to regex patterns if NLP fails
        if not trades:
            trades = self._parse_with_regex(feedback_text)
        
        # Deduplicate and validate trades
        unique_trades = self._deduplicate_trades(trades)
        
        self.logger.info(f"Parsed {len(unique_trades)} trades from feedback: {feedback_text}")
        return unique_trades

    def _parse_with_spacy(self, text: str) -> List[Dict]:
        """Parse trade feedback using spaCy NLP"""
        
        trades = []
        doc = self.nlp(text)
        
        # Extract entities and dependencies
        tickers = [ent.text.upper() for ent in doc.ents if ent.label_ in ['ORG', 'PRODUCT']]
        numbers = [token.text for token in doc if token.like_num]
        actions = [token.lemma_ for token in doc if token.lemma_ in ['buy', 'sell', 'purchase', 'trade']]
        
        # Find action-number-ticker patterns
        for i, action in enumerate(actions):
            if i < len(numbers) and i < len(tickers):
                try:
                    quantity = int(float(numbers[i]))
                    ticker = tickers[i]
                    
                    trades.append({
                        'ticker': ticker,
                        'action': action,
                        'quantity': quantity,
                        'price': 100.0,  # Default price
                        'raw_text': text,
                        'confidence': 0.8
                    })
                except (ValueError, IndexError):
                    continue
        
        return trades

    def _parse_with_gemini(self, text: str) -> List[Dict]:
        """Parse trade feedback using Google Gemini"""
        
        try:
            prompt = f"""
            Extract trading information from this text: "{text}"
            
            Look for:
            1. Stock tickers (e.g., AAPL, TSLA)
            2. Actions (buy, sell, purchase, trade)
            3. Quantities (number of shares or dollar amounts)
            4. Prices (if mentioned)
            
            Return as JSON array with objects containing:
            - ticker: stock symbol
            - action: buy/sell
            - quantity: number of shares or dollar amount
            - price: price per share (if mentioned, otherwise null)
            - confidence: confidence level (0-1)
            
            Example: [{{"ticker": "AAPL", "action": "buy", "quantity": 10, "price": 150.0, "confidence": 0.9}}]
            """
            
            response = self.gemini_model.generate_content(prompt)
            
            try:
                result = json.loads(response.text)
                if isinstance(result, list):
                    return result
                else:
                    return []
            except json.JSONDecodeError:
                return []
                
        except Exception as e:
            self.logger.warning(f"Gemini parsing error: {str(e)}")
            return []

    def _parse_with_regex(self, text: str) -> List[Dict]:
        """Fallback regex parsing for trade feedback"""
        
        trades = []
        
        # Enhanced regex patterns
        patterns = [
            # Buy patterns
            (r'(?:bought|buy|purchased)\s+(\d+)\s+(\w+)(?:\s+at\s+\$?(\d+(?:\.\d+)?))?', 'buy'),
            (r'(\d+)\s+(\w+)\s+(?:bought|purchased)(?:\s+at\s+\$?(\d+(?:\.\d+)?))?', 'buy'),
            (r'(\w+)\s+(?:bought|purchased)\s+(\d+)(?:\s+at\s+\$?(\d+(?:\.\d+)?))?', 'buy'),
            
            # Sell patterns
            (r'(?:sold|sell)\s+(\d+)\s+(\w+)(?:\s+at\s+\$?(\d+(?:\.\d+)?))?', 'sell'),
            (r'(\d+)\s+(\w+)\s+(?:sold)(?:\s+at\s+\$?(\d+(?:\.\d+)?))?', 'sell'),
            (r'(\w+)\s+(?:sold)\s+(\d+)(?:\s+at\s+\$?(\d+(?:\.\d+)?))?', 'sell'),
        ]
        
        for pattern, action in patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                try:
                    groups = match.groups()
                    if len(groups) >= 2:
                        quantity = int(groups[0])
                        ticker = groups[1].upper()
                        
                        price = None
                        if len(groups) > 2 and groups[2]:
                            price = float(groups[2])
                        else:
                            # Try to find price elsewhere in the match
                            price_match = re.search(r'\$?(\d+(?:\.\d+)?)', match.group(0))
                            if price_match:
                                price = float(price_match.group(1))
                        
                        if price is None:
                            price = 100.0  # Default price
                        
                        trades.append({
                            'ticker': ticker,
                            'action': action,
                            'quantity': quantity,
                            'price': price,
                            'raw_text': match.group(0),
                            'confidence': 0.6
                        })
                        
                except (ValueError, IndexError) as e:
                    self.logger.warning(f"Error parsing trade match '{match.group(0)}': {str(e)}")
                    continue
        
        return trades

    def _deduplicate_trades(self, trades: List[Dict]) -> List[Dict]:
        """Remove duplicate trades based on ticker and action"""
        
        seen = set()
        unique_trades = []
        
        for trade in trades:
            key = (trade['ticker'], trade['action'], trade['quantity'])
            if key not in seen:
                seen.add(key)
                unique_trades.append(trade)
        
        return unique_trades

    def parse_outcome_feedback(self, outcome_text: str) -> Dict[str, float]:
        """Parse natural language outcome feedback using NLP"""
        
        if not outcome_text or not outcome_text.strip():
            return {}
        
        outcomes = {}
        outcome_text = outcome_text.lower().strip()
        
        # Use spaCy for entity extraction
        if self.nlp:
            outcomes.update(self._extract_outcomes_with_spacy(outcome_text))
        
        # Use Gemini for complex parsing
        if self.gemini_model:
            try:
                gemini_outcomes = self._extract_outcomes_with_gemini(outcome_text)
                outcomes.update(gemini_outcomes)
            except Exception as e:
                self.logger.warning(f"Gemini outcome parsing failed: {str(e)}")
        
        # Fallback to regex
        if not outcomes:
            outcomes = self._extract_outcomes_with_regex(outcome_text)
        
        self.logger.info(f"Parsed outcomes for {len(outcomes)} tickers: {outcomes}")
        return outcomes

    def _extract_outcomes_with_spacy(self, text: str) -> Dict[str, float]:
        """Extract outcomes using spaCy NLP"""
        
        outcomes = {}
        doc = self.nlp(text)
        
        # Extract tickers and numbers
        tickers = [ent.text.upper() for ent in doc.ents if ent.label_ in ['ORG', 'PRODUCT']]
        numbers = [float(token.text.replace('%', '')) for token in doc if token.like_num]
        
        # Look for percentage changes
        for i, ticker in enumerate(tickers):
            if i < len(numbers):
                # Determine if it's a gain or loss based on context
                ticker_context = text.lower()
                if any(word in ticker_context for word in ['up', 'gained', 'increased', 'positive']):
                    outcomes[ticker] = abs(numbers[i])
                elif any(word in ticker_context for word in ['down', 'lost', 'decreased', 'negative']):
                    outcomes[ticker] = -abs(numbers[i])
                else:
                    outcomes[ticker] = numbers[i]
        
        return outcomes

    def _extract_outcomes_with_gemini(self, text: str) -> Dict[str, float]:
        """Extract outcomes using Google Gemini"""
        
        try:
            prompt = f"""
            Extract stock performance outcomes from this text: "{text}"
            
            Look for:
            1. Stock tickers (e.g., AAPL, TSLA)
            2. Percentage changes (e.g., +5%, -3%)
            3. Whether it's a gain or loss
            
            Return as JSON object with ticker as key and percentage change as value:
            {{"AAPL": 5.2, "TSLA": -3.1}}
            
            Use positive values for gains, negative for losses.
            """
            
            response = self.gemini_model.generate_content(prompt)
            
            try:
                result = json.loads(response.text)
                if isinstance(result, dict):
                    return result
                else:
                    return {}
            except json.JSONDecodeError:
                return {}
                
        except Exception as e:
            self.logger.warning(f"Gemini outcome parsing error: {str(e)}")
            return {}

    def _extract_outcomes_with_regex(self, text: str) -> Dict[str, float]:
        """Fallback regex parsing for outcomes"""
        
        outcomes = {}
        
        # Enhanced outcome patterns
        patterns = [
            (r'(\w+)\s+(?:up|gained?|increased?)\s+(\d+(?:\.\d+)?)%', 'gain'),
            (r'(\w+)\s+(?:down|lost|decreased?|dropped?)\s+(\d+(?:\.\d+)?)%', 'loss'),
            (r'(\w+)\s+(?:\+|-)(\d+(?:\.\d+)?)%', 'change'),
        ]
        
        for pattern, outcome_type in patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                try:
                    ticker = match.group(1).upper()
                    change_value = float(match.group(2))
                    
                    if outcome_type == 'loss':
                        outcomes[ticker] = -change_value
                    elif outcome_type == 'gain':
                        outcomes[ticker] = change_value
                    elif outcome_type == 'change':
                        # Check for explicit sign
                        if '+' in match.group(0):
                            outcomes[ticker] = change_value
                        elif '-' in match.group(0):
                            outcomes[ticker] = -change_value
                        else:
                            outcomes[ticker] = change_value
                            
                except (ValueError, IndexError) as e:
                    self.logger.warning(f"Error parsing outcome match '{match.group(0)}': {str(e)}")
                    continue
        
        return outcomes

    def _analyze_sentiment(self, text: str) -> Dict:
        """Analyze sentiment of user input"""
        
        if not text:
            return {'sentiment': 'neutral', 'confidence': 0.0}
        
        # Use sentiment analysis pipeline
        if self.sentiment_analyzer:
            try:
                result = self.sentiment_analyzer(text)[0]
                return {
                    'sentiment': result['label'].lower(),
                    'confidence': result['score']
                }
            except Exception as e:
                self.logger.warning(f"Sentiment analysis failed: {str(e)}")
        
        # Fallback to simple keyword analysis
        positive_words = ['good', 'great', 'excellent', 'profit', 'gain', 'up', 'positive']
        negative_words = ['bad', 'terrible', 'loss', 'down', 'negative', 'worried']
        
        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            return {'sentiment': 'positive', 'confidence': 0.6}
        elif negative_count > positive_count:
            return {'sentiment': 'negative', 'confidence': 0.6}
        else:
            return {'sentiment': 'neutral', 'confidence': 0.5}

    def _extract_intent(self, text: str) -> str:
        """Extract user intent from text"""
        
        if not text:
            return 'unknown'
        
        text_lower = text.lower()
        
        # Check intent patterns
        for intent, keywords in self.intent_patterns.items():
            if any(keyword in text_lower for keyword in keywords):
                return intent
        
        return 'general_inquiry'

    def _extract_entities(self, text: str) -> Dict:
        """Extract entities from text using spaCy"""
        
        entities = {
            'tickers': [],
            'amounts': [],
            'actions': [],
            'time_expressions': []
        }
        
        if not self.nlp or not text:
            return entities
        
        doc = self.nlp(text)
        
        # Extract entities
        for ent in doc.ents:
            if ent.label_ in ['ORG', 'PRODUCT']:
                entities['tickers'].append(ent.text.upper())
            elif ent.label_ == 'MONEY':
                entities['amounts'].append(ent.text)
            elif ent.label_ == 'TIME':
                entities['time_expressions'].append(ent.text)
        
        # Extract actions
        for token in doc:
            if token.lemma_ in ['buy', 'sell', 'trade', 'purchase']:
                entities['actions'].append(token.lemma_)
        
        return entities

    def get_recent_interactions(self, days: int = 7, interaction_types: Optional[List[str]] = None) -> List[Dict]:
        """Get recent interactions for context"""
        cutoff_date = datetime.now() - timedelta(days=days)
        
        recent = [
            {
                'timestamp': i.timestamp.isoformat(),
                'type': i.interaction_type,
                'content': i.content,
                'context': i.context
            }
            for i in self.interactions 
            if i.timestamp >= cutoff_date and 
               (interaction_types is None or i.interaction_type in interaction_types)
        ]
        
        return recent[-20:]  # Return last 20 interactions max

    def get_full_history(self) -> List[Dict]:
        """Get complete interaction history"""
        return [
            {
                'timestamp': i.timestamp.isoformat(),
                'type': i.interaction_type,
                'content': i.content,
                'context': i.context
            }
            for i in self.interactions
        ]

    def get_performance_metrics(self) -> Dict:
        """Calculate performance metrics from interaction history"""
        
        if not self.interactions:
            return {
                'total_interactions': 0,
                'success_rate': 0.0,
                'average_confidence': 0.0,
                'user_satisfaction': 0.0
            }
        
        # Count interactions by type
        interaction_counts = {}
        for interaction in self.interactions:
            interaction_type = interaction.interaction_type
            interaction_counts[interaction_type] = interaction_counts.get(interaction_type, 0) + 1
        
        # Calculate success rate from feedback
        feedback_interactions = [i for i in self.interactions if i.interaction_type == 'feedback']
        success_count = 0
        
        for feedback in feedback_interactions:
            if 'outcomes' in feedback.content:
                outcomes = feedback.content['outcomes']
                positive_outcomes = sum(1 for outcome in outcomes.values() if outcome > 0)
                if positive_outcomes > len(outcomes) / 2:
                    success_count += 1
        
        success_rate = success_count / len(feedback_interactions) if feedback_interactions else 0.0
        
        # Calculate average confidence
        confidence_scores = []
        for interaction in self.interactions:
            if 'context' in interaction.context and 'user_sentiment' in interaction.context:
                confidence = interaction.context['user_sentiment'].get('confidence', 0.5)
                confidence_scores.append(confidence)
        
        average_confidence = np.mean(confidence_scores) if confidence_scores else 0.0
        
        return {
            'total_interactions': len(self.interactions),
            'interaction_breakdown': interaction_counts,
            'success_rate': success_rate,
            'average_confidence': average_confidence,
            'user_satisfaction': min(1.0, success_rate * 0.7 + average_confidence * 0.3)
        }

    def get_user_insights(self) -> Dict:
        """Generate insights about user behavior and preferences"""
        
        if not self.interactions:
            return {
                'trading_style': 'unknown',
                'experience_level': 'unknown',
                'risk_tolerance': 'moderate',
                'preferred_tickers': [],
                'common_intents': []
            }
        
        # Analyze trading patterns
        ticker_counts = {}
        intent_counts = {}
        sentiment_scores = []
        
        for interaction in self.interactions:
            # Count ticker mentions
            if 'content' in interaction.content and 'recommendations' in interaction.content:
                for ticker in interaction.content['recommendations'].keys():
                    ticker_counts[ticker] = ticker_counts.get(ticker, 0) + 1
            
            # Count intents
            if 'context' in interaction.context and 'user_intent' in interaction.context:
                intent = interaction.context['user_intent']
                intent_counts[intent] = intent_counts.get(intent, 0) + 1
            
            # Collect sentiment scores
            if 'context' in interaction.context and 'user_sentiment' in interaction.context:
                sentiment = interaction.context['user_sentiment']
                if sentiment.get('sentiment') == 'positive':
                    sentiment_scores.append(1.0)
                elif sentiment.get('sentiment') == 'negative':
                    sentiment_scores.append(-1.0)
                else:
                    sentiment_scores.append(0.0)
        
        # Determine trading style
        if intent_counts.get('portfolio_management', 0) > intent_counts.get('trade_execution', 0):
            trading_style = 'portfolio_focused'
        elif intent_counts.get('risk_management', 0) > 2:
            trading_style = 'risk_averse'
        else:
            trading_style = 'active_trader'
        
        # Determine experience level
        total_interactions = len(self.interactions)
        if total_interactions > 50:
            experience_level = 'expert'
        elif total_interactions > 20:
            experience_level = 'intermediate'
        else:
            experience_level = 'beginner'
        
        # Determine risk tolerance
        avg_sentiment = np.mean(sentiment_scores) if sentiment_scores else 0.0
        if avg_sentiment > 0.3:
            risk_tolerance = 'aggressive'
        elif avg_sentiment < -0.3:
            risk_tolerance = 'conservative'
        else:
            risk_tolerance = 'moderate'
        
        return {
            'trading_style': trading_style,
            'experience_level': experience_level,
            'risk_tolerance': risk_tolerance,
            'preferred_tickers': sorted(ticker_counts.items(), key=lambda x: x[1], reverse=True)[:5],
            'common_intents': sorted(intent_counts.items(), key=lambda x: x[1], reverse=True)[:3],
            'average_sentiment': avg_sentiment,
            'interaction_frequency': total_interactions / max(1, (datetime.now() - self.interactions[0].timestamp).days)
        }

    def _update_user_profile(self, interaction: Interaction):
        """Update user profile based on interaction"""
        
        # Update trading style based on interaction type
        if interaction.interaction_type == 'portfolio_review':
            self.user_profile['trading_style'] = 'portfolio_focused'
        elif interaction.interaction_type == 'risk_assessment':
            self.user_profile['trading_style'] = 'risk_averse'
        
        # Update experience level based on interaction complexity
        if 'context' in interaction.context:
            if 'user_intent' in interaction.context:
                intent = interaction.context['user_intent']
                if intent in ['portfolio_management', 'risk_management']:
                    self.user_profile['experience_level'] = 'intermediate'
                elif intent in ['market_analysis', 'performance_tracking']:
                    self.user_profile['experience_level'] = 'expert'
        
        # Update risk tolerance based on sentiment
        if 'context' in interaction.context and 'user_sentiment' in interaction.context:
            sentiment = interaction.context['user_sentiment']
            if sentiment.get('sentiment') == 'positive' and sentiment.get('confidence', 0) > 0.7:
                self.user_profile['risk_tolerance'] = 'aggressive'
            elif sentiment.get('sentiment') == 'negative' and sentiment.get('confidence', 0) > 0.7:
                self.user_profile['risk_tolerance'] = 'conservative'

    def extract_sentiment_from_feedback(self, feedback_text: str) -> Dict:
        """Extract sentiment from user feedback"""
        
        if not feedback_text:
            return {'sentiment': 'neutral', 'confidence': 0.0}
        
        # Use advanced sentiment analysis
        if self.sentiment_analyzer:
            try:
                result = self.sentiment_analyzer(feedback_text)[0]
                return {
                    'sentiment': result['label'].lower(),
                    'confidence': result['score'],
                    'method': 'transformer'
                }
            except Exception as e:
                self.logger.warning(f"Advanced sentiment analysis failed: {str(e)}")
        
        # Fallback to keyword analysis
        return self._analyze_sentiment(feedback_text)

    def get_context_for_recommendations(self) -> Dict:
        """Get context for generating recommendations"""
        
        recent_interactions = self.get_recent_interactions(days=7)
        
        # Extract user preferences from recent interactions
        user_preferences = {
            'recent_tickers': [],
            'recent_actions': [],
            'sentiment_trend': 'neutral',
            'risk_preference': self.user_profile['risk_tolerance']
        }
        
        # Analyze recent interactions
        for interaction in recent_interactions:
            if 'context' in interaction and 'extracted_entities' in interaction['context']:
                entities = interaction['context']['extracted_entities']
                user_preferences['recent_tickers'].extend(entities.get('tickers', []))
                user_preferences['recent_actions'].extend(entities.get('actions', []))
        
        # Calculate sentiment trend
        sentiment_scores = []
        for interaction in recent_interactions:
            if 'context' in interaction and 'user_sentiment' in interaction['context']:
                sentiment = interaction['context']['user_sentiment']
                if sentiment.get('sentiment') == 'positive':
                    sentiment_scores.append(1.0)
                elif sentiment.get('sentiment') == 'negative':
                    sentiment_scores.append(-1.0)
                else:
                    sentiment_scores.append(0.0)
        
        if sentiment_scores:
            avg_sentiment = np.mean(sentiment_scores)
            if avg_sentiment > 0.2:
                user_preferences['sentiment_trend'] = 'positive'
            elif avg_sentiment < -0.2:
                user_preferences['sentiment_trend'] = 'negative'
        
        return {
            'user_profile': self.user_profile,
            'user_preferences': user_preferences,
            'recent_interactions': len(recent_interactions),
            'performance_metrics': self.get_performance_metrics()
        }

    def save_conversation(self, filepath: str):
        """Save conversation history to file"""
        try:
            data = {
                'interactions': [
                    {
                        'timestamp': i.timestamp.isoformat(),
                        'interaction_type': i.interaction_type,
                        'content': i.content,
                        'context': i.context
                    }
                    for i in self.interactions
                ],
                'user_profile': self.user_profile
            }
            
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)
            
            self.logger.info(f"Conversation saved to {filepath}")
            
        except Exception as e:
            self.logger.error(f"Error saving conversation: {str(e)}")

    def load_conversation(self, filepath: str):
        """Load conversation history from file"""
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            self.interactions = []
            for interaction_data in data.get('interactions', []):
                interaction = Interaction(
                    timestamp=datetime.fromisoformat(interaction_data['timestamp']),
                    interaction_type=interaction_data['interaction_type'],
                    content=interaction_data['content'],
                    context=interaction_data.get('context')
                )
                self.interactions.append(interaction)
            
            self.user_profile = data.get('user_profile', self.user_profile)
            
            self.logger.info(f"Conversation loaded from {filepath}")
            
        except Exception as e:
            self.logger.error(f"Error loading conversation: {str(e)}")

    def get_conversation_summary(self) -> Dict:
        """Get summary of conversation history"""
        
        if not self.interactions:
            return {
                'total_interactions': 0,
                'conversation_duration': '0 days',
                'most_common_intent': 'none',
                'user_satisfaction': 0.0
            }
        
        # Calculate conversation duration
        first_interaction = min(i.timestamp for i in self.interactions)
        last_interaction = max(i.timestamp for i in self.interactions)
        duration = (last_interaction - first_interaction).days
        
        # Find most common intent
        intent_counts = {}
        for interaction in self.interactions:
            if interaction.context and 'user_intent' in interaction.context:
                intent = interaction.context['user_intent']
                intent_counts[intent] = intent_counts.get(intent, 0) + 1
        
        most_common_intent = max(intent_counts.items(), key=lambda x: x[1])[0] if intent_counts else 'none'
        
        # Calculate user satisfaction
        performance_metrics = self.get_performance_metrics()
        
        return {
            'total_interactions': len(self.interactions),
            'conversation_duration': f"{duration} days",
            'most_common_intent': most_common_intent,
            'user_satisfaction': performance_metrics['user_satisfaction'],
            'success_rate': performance_metrics['success_rate'],
            'average_confidence': performance_metrics['average_confidence']
        }

    def parse_backtest_request(self, request_text: str) -> Dict:
        """Parse natural language backtesting requests"""
        
        if not request_text or not request_text.strip():
            return {'error': 'No request text provided'}
        
        request_text = request_text.lower().strip()
        
        # Initialize result
        result = {
            'tickers': [],
            'start_date': None,
            'end_date': None,
            'strategy': None,
            'initial_capital': 100000,
            'confidence': 0.0
        }
        
        # Extract tickers
        tickers = self._extract_tickers_from_text(request_text)
        if tickers:
            result['tickers'] = tickers
            result['confidence'] += 0.3
        
        # Extract date range
        date_info = self._extract_date_range_from_text(request_text)
        if date_info:
            result.update(date_info)
            result['confidence'] += 0.4
        
        # Extract strategy
        strategy = self._extract_strategy_from_text(request_text)
        if strategy:
            result['strategy'] = strategy
            result['confidence'] += 0.2
        
        # Extract capital amount
        capital = self._extract_capital_from_text(request_text)
        if capital:
            result['initial_capital'] = capital
            result['confidence'] += 0.1
        
        # Validate required fields
        if not result['tickers']:
            result['error'] = 'No tickers specified'
        elif not result['start_date'] or not result['end_date']:
            result['error'] = 'Incomplete date range'
        
        return result

    def _extract_tickers_from_text(self, text: str) -> List[str]:
        """Extract ticker symbols from text"""
        tickers = []
        
        # Common ticker patterns
        ticker_patterns = [
            r'\b([A-Z]{1,5})\b',  # 1-5 letter tickers
            r'\b([A-Z]{1,5})\s+stock\b',  # Ticker followed by 'stock'
            r'\b([A-Z]{1,5})\s+shares\b'  # Ticker followed by 'shares'
        ]
        
        for pattern in ticker_patterns:
            matches = re.findall(pattern, text.upper())
            tickers.extend(matches)
        
        # Remove duplicates and filter known tickers
        unique_tickers = list(set(tickers))
        known_tickers = self.entity_types['TICKER']
        valid_tickers = [ticker for ticker in unique_tickers if ticker in known_tickers]
        
        return valid_tickers

    def _extract_date_range_from_text(self, text: str) -> Dict:
        """Extract date range from natural language text"""
        
        from datetime import datetime, timedelta
        
        # Common date patterns
        date_patterns = {
            'last_year': r'\b(last\s+year|past\s+year|previous\s+year)\b',
            'last_month': r'\b(last\s+month|past\s+month|previous\s+month)\b',
            'last_quarter': r'\b(last\s+quarter|past\s+quarter|previous\s+quarter)\b',
            'last_6_months': r'\b(last\s+6\s+months|past\s+6\s+months|previous\s+6\s+months)\b',
            'last_30_days': r'\b(last\s+30\s+days|past\s+30\s+days|previous\s+30\s+days)\b',
            'last_90_days': r'\b(last\s+90\s+days|past\s+90\s+days|previous\s+90\s+days)\b'
        }
        
        current_date = datetime.now()
        
        for pattern_name, pattern in date_patterns.items():
            if re.search(pattern, text):
                if pattern_name == 'last_year':
                    start_date = current_date - timedelta(days=365)
                    end_date = current_date
                elif pattern_name == 'last_month':
                    start_date = current_date - timedelta(days=30)
                    end_date = current_date
                elif pattern_name == 'last_quarter':
                    start_date = current_date - timedelta(days=90)
                    end_date = current_date
                elif pattern_name == 'last_6_months':
                    start_date = current_date - timedelta(days=180)
                    end_date = current_date
                elif pattern_name == 'last_30_days':
                    start_date = current_date - timedelta(days=30)
                    end_date = current_date
                elif pattern_name == 'last_90_days':
                    start_date = current_date - timedelta(days=90)
                    end_date = current_date
                
                return {
                    'start_date': start_date,
                    'end_date': end_date
                }
        
        return {}

    def _extract_strategy_from_text(self, text: str) -> Optional[str]:
        """Extract trading strategy from text"""
        
        strategy_keywords = {
            'momentum': ['momentum', 'trend', 'following'],
            'mean_reversion': ['mean reversion', 'reversion', 'bounce'],
            'value': ['value', 'fundamental', 'intrinsic'],
            'growth': ['growth', 'earnings', 'revenue'],
            'dividend': ['dividend', 'income', 'yield'],
            'technical': ['technical', 'chart', 'indicator']
        }
        
        for strategy, keywords in strategy_keywords.items():
            if any(keyword in text for keyword in keywords):
                return strategy
        
        return None

    def _extract_capital_from_text(self, text: str) -> Optional[float]:
        """Extract initial capital amount from text"""
        
        # Look for dollar amounts
        capital_patterns = [
            r'\$(\d+(?:,\d{3})*(?:\.\d{2})?)\s*(?:dollars?)?',
            r'(\d+(?:,\d{3})*(?:\.\d{2})?)\s*dollars?',
            r'capital\s+of\s+\$?(\d+(?:,\d{3})*(?:\.\d{2})?)',
            r'start\s+with\s+\$?(\d+(?:,\d{3})*(?:\.\d{2})?)'
        ]
        
        for pattern in capital_patterns:
            match = re.search(pattern, text)
            if match:
                try:
                    amount_str = match.group(1).replace(',', '')
                    return float(amount_str)
                except ValueError:
                    continue
        
        return None
