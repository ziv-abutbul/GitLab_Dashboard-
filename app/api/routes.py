"""
Main API routes.
Provides metrics endpoints for the dashboard.
"""
from datetime import datetime
from flask import Blueprint, jsonify, request, current_app

from app.services.gitlab_client import GitLabClient, GitLabClientError
from app.api.errors import APIError
from app.utils.logger import get_logger

logger = get_logger(__name__)

api_bp = Blueprint('api', __name__, url_prefix='/api/v1')


@api_bp.route('/config', methods=['GET'])
def get_config():
    """
    Get dashboard configuration.
    
    Returns:
        JSON response with configuration details
    """
    gitlab_config = current_app.config['GITLAB_CONFIG']
    
    return jsonify({
        'gitlab_url': gitlab_config['url'],
        'group_id': gitlab_config['group_id'],
        'cache_enabled': current_app.config['CACHE_ENABLED'],
        'cache_ttl_minutes': current_app.config['CACHE_TTL_MINUTES'],
        'available_periods': ['24h', '7d', '30d']
    }), 200


@api_bp.route('/metrics/overview', methods=['GET'])
def get_metrics_overview():
    """
    Get overview metrics with REAL data from GitLab.
    
    Query Parameters:
        period: Time period ('24h', '7d', '30d')
        group_id: Optional group ID override
    
    Returns:
        JSON response with overview metrics
    """
    # Get query parameters
    period = request.args.get('period', '7d')
    group_id = request.args.get('group_id')
    
    # Validate period
    valid_periods = ['24h', '7d', '30d']
    if period not in valid_periods:
        raise APIError(
            f"Invalid period '{period}'. Must be one of: {valid_periods}",
            status_code=400
        )
    
    # Use default group_id if not provided
    if not group_id:
        gitlab_config = current_app.config['GITLAB_CONFIG']
        group_id = gitlab_config['group_id']
    
    logger.info(f"Fetching REAL metrics for group {group_id}, period {period}")
    
    try:
        # Get metrics service from app context
        metrics_service = current_app.metrics_service
        
        # Fetch real metrics
        summary = metrics_service.get_metrics_summary(period, include_trends=True)
        
        return jsonify(summary.to_dict()), 200
    
    except GitLabClientError as e:
        logger.error(f"GitLab API error: {e}")
        raise APIError(f"Failed to fetch metrics from GitLab: {str(e)}", status_code=503)
    
    except Exception as e:
        logger.exception(f"Unexpected error fetching metrics: {e}")
        raise APIError("Failed to fetch metrics", status_code=500)


@api_bp.route('/metrics/merge-requests', methods=['GET'])
def get_merge_request_metrics():
    """
    Get detailed merge request metrics.
    
    Query Parameters:
        period: Time period ('24h', '7d', '30d')
    
    Returns:
        JSON response with MR metrics
    """
    period = request.args.get('period', '7d')
    
    valid_periods = ['24h', '7d', '30d']
    if period not in valid_periods:
        raise APIError(
            f"Invalid period '{period}'. Must be one of: {valid_periods}",
            status_code=400
        )
    
    try:
        metrics_service = current_app.metrics_service
        summary = metrics_service.get_metrics_summary(period, include_trends=True)
        
        return jsonify({
            'period': period,
            **summary.merge_requests.to_dict()
        }), 200
    
    except Exception as e:
        logger.exception(f"Error fetching MR metrics: {e}")
        raise APIError("Failed to fetch merge request metrics", status_code=500)


@api_bp.route('/metrics/commits', methods=['GET'])
def get_commit_metrics():
    """
    Get detailed commit metrics.
    
    Query Parameters:
        period: Time period ('24h', '7d', '30d')
    
    Returns:
        JSON response with commit metrics
    """
    period = request.args.get('period', '7d')
    
    valid_periods = ['24h', '7d', '30d']
    if period not in valid_periods:
        raise APIError(
            f"Invalid period '{period}'. Must be one of: {valid_periods}",
            status_code=400
        )
    
    try:
        metrics_service = current_app.metrics_service
        summary = metrics_service.get_metrics_summary(period, include_trends=True)
        
        return jsonify({
            'period': period,
            **summary.commits.to_dict()
        }), 200
    
    except Exception as e:
        logger.exception(f"Error fetching commit metrics: {e}")
        raise APIError("Failed to fetch commit metrics", status_code=500)


@api_bp.route('/metrics/pipelines', methods=['GET'])
def get_pipeline_metrics():
    """
    Get detailed pipeline metrics.
    
    Query Parameters:
        period: Time period ('24h', '7d', '30d')
    
    Returns:
        JSON response with pipeline metrics
    """
    period = request.args.get('period', '7d')
    
    valid_periods = ['24h', '7d', '30d']
    if period not in valid_periods:
        raise APIError(
            f"Invalid period '{period}'. Must be one of: {valid_periods}",
            status_code=400
        )
    
    try:
        metrics_service = current_app.metrics_service
        summary = metrics_service.get_metrics_summary(period, include_trends=True)
        
        return jsonify({
            'period': period,
            **summary.pipelines.to_dict()
        }), 200
    
    except Exception as e:
        logger.exception(f"Error fetching pipeline metrics: {e}")
        raise APIError("Failed to fetch pipeline metrics", status_code=500)


@api_bp.route('/metrics/issues', methods=['GET'])
def get_issue_metrics():
    """
    Get detailed issue metrics.
    
    Query Parameters:
        period: Time period ('24h', '7d', '30d')
    
    Returns:
        JSON response with issue metrics
    """
    period = request.args.get('period', '7d')
    
    valid_periods = ['24h', '7d', '30d']
    if period not in valid_periods:
        raise APIError(
            f"Invalid period '{period}'. Must be one of: {valid_periods}",
            status_code=400
        )
    
    try:
        metrics_service = current_app.metrics_service
        summary = metrics_service.get_metrics_summary(period, include_trends=True)
        
        return jsonify({
            'period': period,
            **summary.issues.to_dict()
        }), 200
    
    except Exception as e:
        logger.exception(f"Error fetching issue metrics: {e}")
        raise APIError("Failed to fetch issue metrics", status_code=500)


@api_bp.route('/metrics/contributors', methods=['GET'])
def get_contributor_metrics():
    """
    Get detailed contributor metrics.
    
    Query Parameters:
        period: Time period ('24h', '7d', '30d')
    
    Returns:
        JSON response with contributor metrics
    """
    period = request.args.get('period', '7d')
    
    valid_periods = ['24h', '7d', '30d']
    if period not in valid_periods:
        raise APIError(
            f"Invalid period '{period}'. Must be one of: {valid_periods}",
            status_code=400
        )
    
    try:
        metrics_service = current_app.metrics_service
        summary = metrics_service.get_metrics_summary(period, include_trends=True)
        
        return jsonify({
            'period': period,
            **summary.contributors.to_dict()
        }), 200
    
    except Exception as e:
        logger.exception(f"Error fetching contributor metrics: {e}")
        raise APIError("Failed to fetch contributor metrics", status_code=500)


@api_bp.route('/metrics/projects', methods=['GET'])
def get_project_metrics():
    """
    Get detailed project metrics.
    
    Query Parameters:
        period: Time period ('24h', '7d', '30d')
    
    Returns:
        JSON response with project metrics
    """
    period = request.args.get('period', '7d')
    
    valid_periods = ['24h', '7d', '30d']
    if period not in valid_periods:
        raise APIError(
            f"Invalid period '{period}'. Must be one of: {valid_periods}",
            status_code=400
        )
    
    try:
        metrics_service = current_app.metrics_service
        summary = metrics_service.get_metrics_summary(period, include_trends=True)
        
        return jsonify({
            'period': period,
            **summary.projects.to_dict()
        }), 200
    
    except Exception as e:
        logger.exception(f"Error fetching project metrics: {e}")
        raise APIError("Failed to fetch project metrics", status_code=500)


@api_bp.route('/cache/clear', methods=['POST'])
def clear_cache():
    """
    Clear all cached metrics.
    Admin endpoint for cache management.
    
    Returns:
        JSON response with number of keys cleared
    """
    try:
        cache_service = current_app.cache_service
        cleared = cache_service.clear_pattern('metrics*')
        
        logger.info(f"Cache cleared: {cleared} keys")
        
        return jsonify({
            'message': 'Cache cleared successfully',
            'keys_cleared': cleared
        }), 200
    
    except Exception as e:
        logger.exception(f"Error clearing cache: {e}")
        raise APIError("Failed to clear cache", status_code=500)


@api_bp.route('/gitlab/test', methods=['GET'])
def test_gitlab_connection():
    """
    Test GitLab API connection and fetch basic group info.
    
    Returns:
        JSON response with connection status and group info
    """
    gitlab_config = current_app.config['GITLAB_CONFIG']
    
    try:
        client = current_app.gitlab_client
        
        # Test connection
        if not client.test_connection():
            raise APIError("Failed to connect to GitLab", status_code=503)
        
        # Get group info
        group_info = client.get_group_info(gitlab_config['group_id'])
        
        # Get projects count
        projects = client.get_group_projects(gitlab_config['group_id'])
        
        return jsonify({
            'status': 'connected',
            'gitlab_url': gitlab_config['url'],
            'group': {
                'id': group_info.get('id'),
                'name': group_info.get('name'),
                'full_path': group_info.get('full_path'),
                'description': group_info.get('description'),
                'visibility': group_info.get('visibility')
            },
            'projects_count': len(projects),
            'timestamp': datetime.utcnow().isoformat() + 'Z'
        }), 200
    
    except GitLabClientError as e:
        logger.error(f"GitLab connection test failed: {e}")
        raise APIError(f"GitLab API error: {str(e)}", status_code=503)
    
    except Exception as e:
        logger.exception(f"Unexpected error during GitLab test: {e}")
        raise APIError("Failed to test GitLab connection", status_code=500)
