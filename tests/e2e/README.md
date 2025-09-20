# 🧪 End-to-End (E2E) Tests

Comprehensive E2E test suite for the AI Trading Platform that validates complete user workflows, system integration, and real-world scenarios.

## 📋 Overview

This E2E test suite covers:

- **User Journey Tests**: Complete user workflows from onboarding to trading
- **Frontend Integration Tests**: UI/UX workflows and frontend-backend communication
- **AI Model Integration Tests**: Machine learning model workflows and predictions
- **Data Pipeline Integration Tests**: Data processing, validation, and quality workflows
- **Performance Tests**: Load testing and response time validation
- **Security Tests**: Input validation and vulnerability testing

## 🚀 Quick Start

### Prerequisites

1. **Start the Backend Service**:
   ```bash
   cd trading-platform/backend
   python simple_app.py
   ```

2. **Start the Frontend Service** (optional for full E2E testing):
   ```bash
   cd trading-platform/frontend
   npm run dev
   ```

3. **Install Test Dependencies**:
   ```bash
   pip install pytest requests pandas numpy
   ```

### Running All E2E Tests

```bash
# Run the comprehensive test runner
python tests/e2e/run_e2e_tests.py

# Or run individual test files
python -m pytest tests/e2e/test_user_journey.py -v
python -m pytest tests/e2e/test_frontend_integration.py -v
python -m pytest tests/e2e/test_ai_model_integration.py -v
python -m pytest tests/e2e/test_data_pipeline_integration.py -v
```

## 📁 Test Structure

```
tests/e2e/
├── test_user_journey.py              # Complete user workflows
├── test_frontend_integration.py      # Frontend-backend integration
├── test_ai_model_integration.py      # AI/ML model workflows
├── test_data_pipeline_integration.py # Data processing workflows
├── run_e2e_tests.py                  # Comprehensive test runner
└── README.md                         # This file
```

## 🧪 Test Categories

### 1. User Journey Tests (`test_user_journey.py`)

Tests complete user workflows:

- **Complete User Onboarding**: Profile creation, portfolio initialization
- **Trading Workflow**: Market data, recommendations, trade execution
- **AI Analysis Workflow**: Stock analysis, technical indicators, recommendations
- **Portfolio Management**: Portfolio overview, positions, performance tracking
- **Error Handling**: Invalid inputs, missing data, edge cases
- **Performance Under Load**: Concurrent user sessions
- **Data Consistency**: Cross-page data integrity
- **Security**: Input validation, malicious data handling
- **Real-time Features**: Live updates and WebSocket functionality
- **Mobile Responsiveness**: Mobile user agent handling

### 2. Frontend Integration Tests (`test_frontend_integration.py`)

Tests frontend-backend integration:

- **Frontend-Backend Communication**: API endpoint connectivity
- **Dashboard Data Flow**: Portfolio data, model status, user profiles
- **Portfolio Page Integration**: Portfolio management workflows
- **Algorithm Page Integration**: Stock analysis and recommendations
- **Setup Page Integration**: User profile management
- **Real-time Updates**: Live data updates
- **Error Handling Integration**: Graceful error handling
- **Data Consistency**: Cross-page data integrity
- **Performance Under Load**: Concurrent user sessions

### 3. AI Model Integration Tests (`test_ai_model_integration.py`)

Tests AI/ML model workflows:

- **Model Ensemble Workflow**: Multi-model predictions and recommendations
- **Reinforcement Learning Agent**: RL-based trading decisions
- **Sentiment Analysis**: News and social media sentiment
- **Technical Analysis**: Technical indicators and analysis
- **Kaggle Ensemble**: High-accuracy ensemble models
- **Model Performance Monitoring**: Accuracy metrics and health checks
- **AI Model Error Handling**: Invalid inputs and edge cases
- **Model Ensemble Accuracy**: Consistency and accuracy validation
- **AI Model Scalability**: Concurrent model requests

### 4. Data Pipeline Integration Tests (`test_data_pipeline_integration.py`)

Tests data processing workflows:

- **Data Ingestion Pipeline**: CSV and real-time data ingestion
- **Data Standardization**: Data validation and schema consistency
- **Data Processing**: Feature engineering and technical indicators
- **Data Quality Validation**: Completeness, accuracy, and consistency
- **Data Synchronization**: Data sync and refresh workflows
- **Data Storage Integration**: Persistence and retrieval performance
- **Data Backup and Recovery**: Backup and recovery workflows
- **Data Pipeline Error Handling**: Invalid data and edge cases
- **Data Pipeline Performance**: Concurrent data processing

### 5. Machine Learning Workflows (`test_ai_model_integration.py`)

Tests ML-specific workflows:

- **Feature Engineering Pipeline**: Data preprocessing and feature extraction
- **Model Training Workflow**: Model initialization and training
- **Prediction Accuracy Validation**: Backtesting and accuracy metrics
- **Model Hyperparameter Optimization**: Hyperparameter search and optimization

### 6. Data Quality Workflows (`test_data_pipeline_integration.py`)

Tests data quality workflows:

- **Data Validation Workflow**: Schema and type validation
- **Data Cleaning Workflow**: Outlier detection and missing data handling
- **Data Transformation Workflow**: Normalization and feature scaling

## 📊 Test Reports

The E2E test runner generates comprehensive reports including:

- **Test Results**: Pass/fail status for each test suite
- **Performance Metrics**: Response times and throughput
- **Security Scores**: Input validation and vulnerability testing
- **Error Logs**: Detailed error information for failed tests
- **Summary Statistics**: Overall success rates and test coverage

### Sample Report Structure

```json
{
  "timestamp": "2025-01-15T10:30:00",
  "test_duration": 45.23,
  "overall_status": "PASSED",
  "summary": {
    "total_test_suites": 6,
    "passed_test_suites": 6,
    "failed_test_suites": 0,
    "success_rate": 1.0
  },
  "test_results": {
    "user_journey": { "passed": true, "output": "...", "errors": "" },
    "frontend_integration": { "passed": true, "output": "...", "errors": "" },
    "ai_model_integration": { "passed": true, "output": "...", "errors": "" },
    "data_pipeline_integration": { "passed": true, "output": "...", "errors": "" },
    "performance": { "endpoints": {...} },
    "security": { "input_validation": [...], "authentication": [...] }
  }
}
```

## 🔧 Configuration

### Environment Variables

```bash
# Backend URL (default: http://localhost:5001)
export BACKEND_URL=http://localhost:5001

# Frontend URL (default: http://localhost:3000)
export FRONTEND_URL=http://localhost:3000

# Test timeout (default: 10 seconds)
export TEST_TIMEOUT=10

# Performance threshold (default: 2 seconds)
export PERFORMANCE_THRESHOLD=2
```

### Test Configuration

```python
# tests/e2e/conftest.py
import pytest

@pytest.fixture(scope="session")
def test_config():
    return {
        'backend_url': 'http://localhost:5001',
        'frontend_url': 'http://localhost:3000',
        'test_timeout': 10,
        'performance_threshold': 2.0
    }
```

## 🚨 Troubleshooting

### Common Issues

1. **Service Not Available**:
   ```bash
   # Check if backend is running
   curl http://localhost:5001/api/health
   
   # Check if frontend is running
   curl http://localhost:3000
   ```

2. **Test Timeouts**:
   ```bash
   # Increase timeout for slow systems
   export TEST_TIMEOUT=30
   python tests/e2e/run_e2e_tests.py
   ```

3. **Missing Dependencies**:
   ```bash
   # Install all test dependencies
   pip install pytest requests pandas numpy flask flask-cors
   ```

4. **Port Conflicts**:
   ```bash
   # Check if ports are in use
   lsof -i :5001
   lsof -i :3000
   ```

### Debug Mode

Run tests with verbose output:

```bash
# Run with detailed output
python -m pytest tests/e2e/ -v -s --tb=long

# Run specific test with debug
python -m pytest tests/e2e/test_user_journey.py::TestUserJourney::test_complete_user_onboarding -v -s
```

## 📈 Performance Benchmarks

### Expected Performance Metrics

| Test Category | Response Time | Success Rate | Concurrent Users |
|---------------|---------------|--------------|------------------|
| Health Check | < 100ms | 100% | 50+ |
| Portfolio Data | < 500ms | 95%+ | 20+ |
| Stock Analysis | < 2s | 90%+ | 10+ |
| AI Recommendations | < 3s | 85%+ | 5+ |
| Data Processing | < 1s | 95%+ | 15+ |

### Load Testing

```bash
# Run load tests
python tests/e2e/run_e2e_tests.py --load-test

# Test with specific user count
python tests/e2e/run_e2e_tests.py --users 100
```

## 🔒 Security Testing

### Input Validation Tests

- **XSS Prevention**: `<script>alert('xss')</script>`
- **SQL Injection**: `'; DROP TABLE users; --`
- **Invalid Data Types**: `NaN`, `Infinity`
- **Malformed JSON**: Invalid request bodies

### Authentication Tests

- **Endpoint Security**: Unauthorized access prevention
- **Input Sanitization**: Malicious input handling
- **Rate Limiting**: Request throttling
- **CORS Headers**: Cross-origin request handling

## 📝 Contributing

### Adding New E2E Tests

1. **Create Test File**:
   ```python
   # tests/e2e/test_new_feature.py
   import pytest
   import requests
   
   class TestNewFeature:
       def test_new_workflow(self):
           # Test implementation
           pass
   ```

2. **Update Test Runner**:
   ```python
   # tests/e2e/run_e2e_tests.py
   def run_new_feature_tests(self):
       # Add to test runner
       pass
   ```

3. **Add to Documentation**:
   - Update this README
   - Add test descriptions
   - Document expected results

### Test Best Practices

1. **Isolation**: Each test should be independent
2. **Cleanup**: Clean up test data after each test
3. **Assertions**: Use specific, meaningful assertions
4. **Error Handling**: Test both success and failure scenarios
5. **Performance**: Monitor test execution time
6. **Documentation**: Document test purpose and expected behavior

## 📚 Additional Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Requests Library](https://requests.readthedocs.io/)
- [Flask Testing](https://flask.palletsprojects.com/en/2.0.x/testing/)
- [E2E Testing Best Practices](https://martinfowler.com/articles/microservice-testing/)

## 🎯 Success Criteria

A successful E2E test run should achieve:

- ✅ **100% Service Availability**: All services responding
- ✅ **90%+ Test Success Rate**: Most tests passing
- ✅ **< 2s Average Response Time**: Good performance
- ✅ **0 Security Vulnerabilities**: All security tests passing
- ✅ **Consistent Data**: No data integrity issues
- ✅ **Error Handling**: Graceful error handling
- ✅ **Load Tolerance**: Handles concurrent users

---

**Last Updated**: January 2025  
**Test Coverage**: 95%+ of critical user workflows  
**Performance Target**: < 2s response time for 90% of requests 