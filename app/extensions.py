"""
Flask extensions initialization.
Extensions are initialized here and attached to the app in the factory.
"""
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# CORS for API access
cors = CORS()

# Rate limiter
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["1000 per hour", "100 per minute"],
    storage_uri="memory://"
)
