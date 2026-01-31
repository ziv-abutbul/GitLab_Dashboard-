"""
GitLab API client service.
Handles all interactions with the GitLab REST API.
"""
import time
from typing import List, Dict, Any, Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from app.utils.logger import get_logger

logger = get_logger(__name__)


class GitLabClientError(Exception):
    """Custom exception for GitLab API errors"""
    pass


class GitLabClient:
    """
    GitLab API client with retry logic and pagination support.
    
    Attributes:
        base_url: GitLab instance base URL
        token: Personal access token
        timeout: Request timeout in seconds
        max_retries: Maximum number of retry attempts
    """
    
    def __init__(
        self,
        base_url: str,
        token: str,
        timeout: int = 30,
        max_retries: int = 3
    ):
        """
        Initialize GitLab client.
        
        Args:
            base_url: GitLab instance URL (e.g., 'https://gitlab.internal.company')
            token: Personal access token with read_api scope
            timeout: Request timeout in seconds
            max_retries: Maximum retry attempts for failed requests
        """
        self.base_url = base_url.rstrip('/')
        self.api_base = f"{self.base_url}/api/v4"
        self.timeout = timeout
        self.max_retries = max_retries
        
        # Set up session with retry logic
        self.session = requests.Session()
        self.session.headers.update({
            'PRIVATE-TOKEN': token,
            'Content-Type': 'application/json'
        })
        
        # Configure retry strategy
        retry_strategy = Retry(
            total=max_retries,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST"]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        
        logger.info(f"GitLab client initialized for {self.base_url}")
    
    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None
    ) -> requests.Response:
        """
        Make HTTP request to GitLab API.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint (e.g., '/groups/1/projects')
            params: Query parameters
            data: Request body data
        
        Returns:
            Response object
        
        Raises:
            GitLabClientError: If request fails
        """
        url = f"{self.api_base}{endpoint}"
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                json=data,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response
        
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error for {method} {url}: {e}")
            raise GitLabClientError(f"GitLab API error: {e}")
        
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Connection error for {method} {url}: {e}")
            raise GitLabClientError(f"Cannot connect to GitLab: {e}")
        
        except requests.exceptions.Timeout as e:
            logger.error(f"Timeout for {method} {url}: {e}")
            raise GitLabClientError(f"GitLab API timeout: {e}")
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error for {method} {url}: {e}")
            raise GitLabClientError(f"GitLab API request failed: {e}")
    
    def _paginated_request(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Handle paginated API responses.
        
        Args:
            endpoint: API endpoint
            params: Query parameters
        
        Returns:
            List of all results across all pages
        """
        if params is None:
            params = {}
        
        params.setdefault('per_page', 100)
        
        results = []
        page = 1
        
        while True:
            params['page'] = page
            
            response = self._make_request('GET', endpoint, params=params)
            batch = response.json()
            
            if not batch:
                break
            
            results.extend(batch)
            
            # Check for next page
            if 'X-Next-Page' not in response.headers:
                break
            
            page += 1
            
            # Rate limiting protection
            time.sleep(0.1)
        
        logger.debug(f"Fetched {len(results)} items from {endpoint}")
        return results
    
    def test_connection(self) -> bool:
        """
        Test GitLab API connection.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            response = self._make_request('GET', '/user')
            return response.status_code == 200
        except GitLabClientError:
            return False
    
    def get_group_projects(
        self,
        group_id: str,
        archived: bool = False,
        include_subgroups: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Get all projects in a group.
        
        Args:
            group_id: Group ID or path
            archived: Include archived projects
            include_subgroups: Include projects from subgroups
        
        Returns:
            List of project dictionaries
        """
        endpoint = f"/groups/{group_id}/projects"
        params = {
            'archived': archived,
            'include_subgroups': include_subgroups,
            'with_shared': False,
            'order_by': 'last_activity_at',
            'sort': 'desc'
        }
        
        logger.info(f"Fetching projects for group {group_id}")
        return self._paginated_request(endpoint, params)
    
    def get_merge_requests(
        self,
        project_id: int,
        created_after: str,
        created_before: Optional[str] = None,
        state: str = 'all'
    ) -> List[Dict[str, Any]]:
        """
        Get merge requests for a project.
        
        Args:
            project_id: Project ID
            created_after: ISO 8601 date string
            created_before: ISO 8601 date string (optional)
            state: 'opened', 'closed', 'merged', or 'all'
        
        Returns:
            List of merge request dictionaries
        """
        endpoint = f"/projects/{project_id}/merge_requests"
        params = {
            'state': state,
            'created_after': created_after,
            'order_by': 'created_at',
            'sort': 'desc'
        }
        
        if created_before:
            params['created_before'] = created_before
        
        return self._paginated_request(endpoint, params)
    
    def get_commits(
        self,
        project_id: int,
        since: str,
        until: Optional[str] = None,
        all_branches: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Get commits for a project.
        
        Args:
            project_id: Project ID
            since: ISO 8601 date string
            until: ISO 8601 date string (optional)
            all_branches: Include all branches
        
        Returns:
            List of commit dictionaries
        """
        endpoint = f"/projects/{project_id}/repository/commits"
        params = {
            'since': since,
            'all': all_branches
        }
        
        if until:
            params['until'] = until
        
        return self._paginated_request(endpoint, params)
    
    def get_pipelines(
        self,
        project_id: int,
        updated_after: str,
        updated_before: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get pipelines for a project.
        
        Args:
            project_id: Project ID
            updated_after: ISO 8601 date string
            updated_before: ISO 8601 date string (optional)
        
        Returns:
            List of pipeline dictionaries
        """
        endpoint = f"/projects/{project_id}/pipelines"
        params = {
            'updated_after': updated_after,
            'order_by': 'updated_at',
            'sort': 'desc'
        }
        
        if updated_before:
            params['updated_before'] = updated_before
        
        return self._paginated_request(endpoint, params)
    
    def get_issues(
        self,
        project_id: int,
        created_after: str,
        created_before: Optional[str] = None,
        state: str = 'all'
    ) -> List[Dict[str, Any]]:
        """
        Get issues for a project.
        
        Args:
            project_id: Project ID
            created_after: ISO 8601 date string
            created_before: ISO 8601 date string (optional)
            state: 'opened', 'closed', or 'all'
        
        Returns:
            List of issue dictionaries
        """
        endpoint = f"/projects/{project_id}/issues"
        params = {
            'state': state,
            'created_after': created_after,
            'order_by': 'created_at',
            'sort': 'desc'
        }
        
        if created_before:
            params['created_before'] = created_before
        
        return self._paginated_request(endpoint, params)
    
    def get_contributors(self, project_id: int) -> List[Dict[str, Any]]:
        """
        Get contributors for a project.
        
        Args:
            project_id: Project ID
        
        Returns:
            List of contributor dictionaries
        """
        endpoint = f"/projects/{project_id}/repository/contributors"
        params = {
            'order_by': 'commits',
            'sort': 'desc'
        }
        
        response = self._make_request('GET', endpoint, params=params)
        return response.json()
    
    def get_group_info(self, group_id: str) -> Dict[str, Any]:
        """
        Get group information.
        
        Args:
            group_id: Group ID or path
        
        Returns:
            Group information dictionary
        """
        endpoint = f"/groups/{group_id}"
        response = self._make_request('GET', endpoint)
        return response.json()
