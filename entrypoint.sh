#!/bin/bash
# Phase 4: Production Entrypoint Script

set -e

echo "🚀 Starting Phase 4 Production Trading System"
echo "=================================================="

# Set default environment
export ENVIRONMENT=${ENVIRONMENT:-production}
export API_PORT=${API_PORT:-8080}
export WORKERS=${WORKERS:-4}

# Create necessary directories
mkdir -p /app/logs
mkdir -p /app/data/cache

# Wait for database to be ready
echo "⏳ Waiting for database..."
until pg_isready -h postgres -p 5432 -U postgres; do
    echo "Database is unavailable - sleeping"
    sleep 2
done
echo "✅ Database is ready"

# Wait for Redis to be ready
echo "⏳ Waiting for Redis..."
until redis-cli -h redis -p 6379 ping; do
    echo "Redis is unavailable - sleeping"
    sleep 2
done
echo "✅ Redis is ready"

# Run database migrations (if any)
echo "🔄 Running database setup..."
if [ -f "/app/database/setup.py" ]; then
    python /app/database/setup.py
fi

# Initialize AI models
echo "🧠 Initializing AI models..."
python -c "
try:
    from Python_RL.enhanced_trading_system import EnhancedTradingSystem
    system = EnhancedTradingSystem()
    print('✅ AI models initialized successfully')
except Exception as e:
    print(f'⚠️  Warning: Could not initialize AI models: {e}')
"

# Validate configuration
echo "🔍 Validating configuration..."
python -c "
from production_config import config
validation = config.validate_config()
print(f'Configuration status: {validation[\"status\"]}')
if validation['errors']:
    print('❌ Configuration errors:')
    for error in validation['errors']:
        print(f'  - {error}')
    exit(1)
if validation['warnings']:
    print('⚠️  Configuration warnings:')
    for warning in validation['warnings']:
        print(f'  - {warning}')
"

# Start monitoring (if enabled)
if [ "${PROMETHEUS_ENABLED:-true}" = "true" ]; then
    echo "📊 Starting metrics collection..."
    python -c "
from prometheus_client import start_http_server, Counter, Histogram
start_http_server(${METRICS_PORT:-8081})
print('✅ Metrics server started on port ${METRICS_PORT:-8081}')
" &
fi

# Set up signal handlers for graceful shutdown
_term() {
    echo "🛑 Received SIGTERM, shutting down gracefully..."
    kill -TERM "$child" 2>/dev/null || true
    exit 0
}

_int() {
    echo "🛑 Received SIGINT, shutting down gracefully..."
    kill -INT "$child" 2>/dev/null || true
    exit 0
}

trap _term SIGTERM
trap _int SIGINT

echo "🌟 Starting production server..."
echo "   Environment: ${ENVIRONMENT}"
echo "   Port: ${API_PORT}"
echo "   Workers: ${WORKERS}"
echo "   Host: ${HOST:-0.0.0.0}"
echo "=================================================="

# Start the application
if [ "$ENVIRONMENT" = "production" ]; then
    # Production mode with Gunicorn
    exec gunicorn \
        --bind ${HOST:-0.0.0.0}:${API_PORT} \
        --workers ${WORKERS} \
        --worker-class uvicorn.workers.UvicornWorker \
        --worker-connections 1000 \
        --max-requests 1000 \
        --max-requests-jitter 50 \
        --timeout 30 \
        --keepalive 2 \
        --preload \
        --access-logfile - \
        --error-logfile - \
        --log-level ${LOG_LEVEL:-info} \
        --capture-output \
        --enable-stdio-inheritance \
        backend.portfolio_recommendation_api:app &
    
    child=$!
    wait "$child"
else
    # Development mode
    exec python backend/portfolio_recommendation_api.py &
    child=$!
    wait "$child"
fi 