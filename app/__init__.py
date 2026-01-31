"""
Flask application factory.
Creates and configures the Flask application instance.
"""
from flask import Flask, g, render_template
from app.utils.date_utils import format_time
from app.config import get_config
from app.extensions import cors, limiter
from app.api import health_bp, api_bp, register_error_handlers
from app.services import GitLabClient, CacheService, MetricsService
from app.utils.logger import get_logger

logger = get_logger(__name__)


def create_app(config_name: str = None) -> Flask:
    """
    Application factory pattern.
    
    Args:
        config_name: Configuration name ('development', 'production', 'testing')
    
    Returns:
        Configured Flask application instance
    """
    app = Flask(__name__, template_folder='../frontend/templates', static_folder='../frontend/static')
    
    # Load configuration
    if config_name:
        from app.config import config_by_name
        config = config_by_name.get(config_name, get_config())
    else:
        config = get_config()
    
    app.config.from_object(config)
    app.jinja_env.filters['formatTime'] = format_time
    
    # Store GitLab and Redis configuration in app.config
    app.config['GITLAB_CONFIG'] = config.get_gitlab_config()
    app.config['REDIS_CONFIG'] = config.get_redis_config()
    app.config['CACHE_ENABLED'] = config.CACHE_ENABLED
    app.config['CACHE_TTL_MINUTES'] = config.CACHE_TTL_MINUTES
    
    # Validate configuration
    is_valid, error_message = config.validate()
    if not is_valid:
        logger.error(f"Configuration validation failed: {error_message}")
        raise ValueError(f"Invalid configuration: {error_message}")
    
    logger.info(f"Starting application with {config.FLASK_ENV} configuration")
    
    # Initialize services
    initialize_services(app)
    
    # Initialize extensions
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})
    limiter.init_app(app)
    
    # Register blueprints
    app.register_blueprint(health_bp)
    app.register_blueprint(api_bp)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Add frontend route
    @app.route('/')
    def index():
        """Serve the dashboard frontend"""
        return render_template('index.html')
    
    # Add request logging
    @app.before_request
    def log_request():
        from flask import request
        logger.debug(f"Request: {request.method} {request.path}")
    
    @app.after_request
    def log_response(response):
        from flask import request
        logger.debug(
            f"Response: {request.method} {request.path} - {response.status_code}"
        )
        return response
    
    logger.info("Application initialized successfully")
    
    return app


def initialize_services(app: Flask):
    """Initialize application services"""
    gitlab_config = app.config['GITLAB_CONFIG']
    redis_config = app.config['REDIS_CONFIG']
    
    # Initialize GitLab client
    gitlab_client = GitLabClient(
        base_url=gitlab_config['url'],
        token=gitlab_config['token'],
        timeout=gitlab_config['timeout'],
        max_retries=gitlab_config['max_retries']
    )
    
    # Initialize cache service
    cache_service = CacheService(
        redis_url=redis_config['url'],
        enabled=redis_config['enabled'],
        ttl_minutes=redis_config['ttl_minutes']
    )
    
    # Initialize metrics service
    metrics_service = MetricsService(
        gitlab_client=gitlab_client,
        cache_service=cache_service,
        group_id=gitlab_config['group_id']
    )
    
    # Store services in app context
    app.gitlab_client = gitlab_client
    app.cache_service = cache_service
    app.metrics_service = metrics_service
    
    logger.info("Services initialized successfully")


def get_metrics_service() -> MetricsService:
    """Get metrics service from current app context"""
    from flask import current_app
    return current_app.metrics_service


def get_cache_service() -> CacheService:
    """Get cache service from current app context"""
    from flask import current_app
    return current_app.cache_service


def get_gitlab_client() -> GitLabClient:
    """Get GitLab client from current app context"""
    from flask import current_app
    return current_app.gitlab_client
