"""
WSGI entry point for the application.
Used by Gunicorn and other WSGI servers.
"""
import os
from app import create_app
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Create application instance
application = create_app()

if __name__ == '__main__':
    # Development server
    host = application.config.get('HOST', '0.0.0.0')
    port = application.config.get('PORT', 5000)
    debug = application.config.get('DEBUG', False)
    
    logger.info(f"Starting development server on {host}:{port}")
    application.run(host=host, port=port, debug=debug)
