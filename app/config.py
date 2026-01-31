"""
Application configuration module.
Loads configuration from environment variables with sensible defaults.
"""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Base configuration class"""
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    FLASK_ENV = os.getenv('FLASK_ENV', 'production')
    DEBUG = os.getenv('FLASK_DEBUG', 'false').lower() == 'true'
    
    # Server Configuration
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    MAX_WORKERS = int(os.getenv('MAX_WORKERS', 4))
    WORKER_TIMEOUT = int(os.getenv('WORKER_TIMEOUT', 30))
    
    # GitLab Configuration
    GITLAB_URL = os.getenv('GITLAB_URL', '').rstrip('/')
    GITLAB_TOKEN = os.getenv('GITLAB_TOKEN', '')
    GITLAB_GROUP_ID = os.getenv('GITLAB_GROUP_ID', '')
    
    # Redis Configuration
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    REDIS_ENABLED = os.getenv('REDIS_ENABLED', 'true').lower() == 'true'
    
    # Cache Configuration
    CACHE_TTL_MINUTES = int(os.getenv('CACHE_TTL_MINUTES', 15))
    CACHE_ENABLED = os.getenv('CACHE_ENABLED', 'true').lower() == 'true'
    
    # API Configuration
    REQUEST_TIMEOUT_SECONDS = int(os.getenv('REQUEST_TIMEOUT_SECONDS', 30))
    MAX_RETRIES = int(os.getenv('MAX_RETRIES', 3))
    RATE_LIMIT_PER_MINUTE = int(os.getenv('RATE_LIMIT_PER_MINUTE', 100))
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = os.getenv('LOG_FORMAT', 'json')
    
    @classmethod
    def validate(cls) -> tuple[bool, Optional[str]]:
        """
        Validate required configuration.
        Returns: (is_valid, error_message)
        """
        if not cls.GITLAB_URL:
            return False, "GITLAB_URL environment variable is required"
        
        if not cls.GITLAB_TOKEN:
            return False, "GITLAB_TOKEN environment variable is required"
        
        if not cls.GITLAB_GROUP_ID:
            return False, "GITLAB_GROUP_ID environment variable is required"
        
        if not cls.GITLAB_URL.startswith(('http://', 'https://')):
            return False, "GITLAB_URL must start with http:// or https://"
        
        return True, None
    
    @classmethod
    def get_redis_config(cls) -> dict:
        """Get Redis configuration as dictionary"""
        return {
            'url': cls.REDIS_URL,
            'enabled': cls.REDIS_ENABLED,
            'ttl_minutes': cls.CACHE_TTL_MINUTES,
        }
    
    @classmethod
    def get_gitlab_config(cls) -> dict:
        """Get GitLab configuration as dictionary"""
        return {
            'url': cls.GITLAB_URL,
            'token': cls.GITLAB_TOKEN,
            'group_id': cls.GITLAB_GROUP_ID,
            'timeout': cls.REQUEST_TIMEOUT_SECONDS,
            'max_retries': cls.MAX_RETRIES,
        }


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    FLASK_ENV = 'development'


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    FLASK_ENV = 'production'


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    REDIS_ENABLED = False
    CACHE_ENABLED = False


# Configuration dictionary
config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': ProductionConfig,
}


def get_config() -> Config:
    """Get configuration based on FLASK_ENV"""
    env = os.getenv('FLASK_ENV', 'production')
    return config_by_name.get(env, ProductionConfig)
