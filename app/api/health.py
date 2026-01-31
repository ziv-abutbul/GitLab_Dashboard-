"""
Health check endpoints.
Provides health and readiness checks for the application.
"""
from datetime import datetime
from flask import Blueprint, jsonify, current_app

from app.services.gitlab_client import GitLabClient, GitLabClientError
from app.utils.logger import get_logger

logger = get_logger(__name__)

health_bp = Blueprint('health', __name__)


@health_bp.route('/health', methods=['GET'])
def health_check():
    """
    Basic health check endpoint.
    Returns 200 if application is running.
    
    Returns:
        JSON response with status and timestamp
    """
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat() + 'Z',
        'service': 'gitlab-dashboard'
    }), 200


@health_bp.route('/ready', methods=['GET'])
def readiness_check():
    """
    Readiness check endpoint.
    Verifies GitLab connectivity and cache availability.
    
    Returns:
        JSON response with detailed readiness status
    """
    gitlab_config = current_app.config['GITLAB_CONFIG']
    
    # Test GitLab connection
    gitlab_connected = False
    gitlab_error = None
    
    try:
        client = current_app.gitlab_client
        gitlab_connected = client.test_connection()
    except Exception as e:
        gitlab_error = str(e)
        logger.error(f"GitLab connection failed: {e}")
    
    # Test cache availability
    cache_available = False
    try:
        cache_service = current_app.cache_service
        cache_available = cache_service.is_available()
    except Exception as e:
        logger.error(f"Cache check failed: {e}")
    
    # Determine overall readiness
    is_ready = gitlab_connected
    status_code = 200 if is_ready else 503
    
    response = {
        'status': 'ready' if is_ready else 'not_ready',
        'timestamp': datetime.utcnow().isoformat() + 'Z',
        'checks': {
            'gitlab_connected': gitlab_connected,
            'cache_available': cache_available
        }
    }
    
    if gitlab_error:
        response['checks']['gitlab_error'] = gitlab_error
    
    return jsonify(response), status_code


@health_bp.route('/ping', methods=['GET'])
def ping():
    """
    Simple ping endpoint.
    
    Returns:
        Pong response
    """
    return jsonify({'message': 'pong'}), 200
