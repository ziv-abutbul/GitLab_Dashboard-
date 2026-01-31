"""
Metrics aggregation service.
Fetches data from GitLab and aggregates metrics across projects.
"""
from datetime import datetime
from typing import List, Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import pytz

from app.services.gitlab_client import GitLabClient, GitLabClientError
from app.services.cache_service import CacheService
from app.models.metrics import (
    TrendData,
    MergeRequestMetrics,
    CommitMetrics,
    PipelineMetrics,
    IssueMetrics,
    ContributorMetrics,
    ProjectMetrics,
    MetricsSummary
)
from app.utils.date_utils import (
    get_period_dates,
    get_previous_period_dates,
    format_iso8601,
    calculate_trend,
    hours_between
)
from app.utils.logger import get_logger

logger = get_logger(__name__)


class MetricsService:
    """
    Service for aggregating metrics from GitLab.
    Handles caching, parallel fetching, and trend calculations.
    """
    
    def __init__(
        self,
        gitlab_client: GitLabClient,
        cache_service: CacheService,
        group_id: str
    ):
        """
        Initialize metrics service.
        
        Args:
            gitlab_client: GitLab API client
            cache_service: Cache service instance
            group_id: GitLab group ID
        """
        self.gitlab = gitlab_client
        self.cache = cache_service
        self.group_id = group_id
    
    def get_metrics_summary(
        self,
        period: str,
        include_trends: bool = True
    ) -> MetricsSummary:
        """
        Get complete metrics summary for a period.
        
        Args:
            period: Time period ('24h', '7d', '30d')
            include_trends: Calculate trends vs previous period
        
        Returns:
            MetricsSummary object
        """
        # Check cache first
        cache_key = self.cache.get_cache_key('metrics_summary', self.group_id, period)
        cached = self.cache.get(cache_key)
        
        if cached:
            logger.info(f"Returning cached metrics for {self.group_id}/{period}")
            return MetricsSummary(**cached)
        
        logger.info(f"Fetching fresh metrics for {self.group_id}/{period}")
        
        # Get date ranges
        start_date, end_date = get_period_dates(period)
        
        # Get group info
        try:
            group_info = self.gitlab.get_group_info(self.group_id)
            group_name = group_info.get('name', self.group_id)
        except GitLabClientError:
            group_name = self.group_id
        
        # Get all projects
        projects = self.gitlab.get_group_projects(self.group_id)
        logger.info(f"Found {len(projects)} projects in group {self.group_id}")
        
        # Fetch metrics for all projects in parallel
        project_data = self._fetch_all_project_data(
            projects,
            format_iso8601(start_date),
            format_iso8601(end_date)
        )
        
        # Aggregate metrics
        mr_metrics = self._aggregate_merge_requests(project_data, projects)
        commit_metrics = self._aggregate_commits(project_data, projects, period)
        pipeline_metrics = self._aggregate_pipelines(project_data, projects)
        issue_metrics = self._aggregate_issues(project_data, projects)
        contributor_metrics = self._aggregate_contributors(project_data, projects)
        project_metrics = self._aggregate_projects(projects, project_data)
        
        # Calculate trends if requested
        if include_trends:
            self._add_trends(
                period,
                mr_metrics,
                commit_metrics,
                pipeline_metrics,
                issue_metrics
            )
        
        # Create summary
        summary = MetricsSummary(
            group_id=self.group_id,
            group_name=group_name,
            period=period,
            timestamp=datetime.now(pytz.UTC).isoformat(),
            merge_requests=mr_metrics,
            commits=commit_metrics,
            pipelines=pipeline_metrics,
            issues=issue_metrics,
            contributors=contributor_metrics,
            projects=project_metrics
        )
        
        # Cache the result
        self.cache.set(cache_key, summary.to_dict())
        
        return summary
    
    def _fetch_all_project_data(
        self,
        projects: List[Dict],
        start_date: str,
        end_date: str
    ) -> Dict[int, Dict[str, Any]]:
        """
        Fetch data for all projects in parallel.
        
        Args:
            projects: List of project dictionaries
            start_date: ISO 8601 start date
            end_date: ISO 8601 end date
        
        Returns:
            Dictionary mapping project_id to project data
        """
        project_data = {}
        
        # Use ThreadPoolExecutor for parallel fetching
        with ThreadPoolExecutor(max_workers=10) as executor:
            future_to_project = {
                executor.submit(
                    self._fetch_project_data,
                    project['id'],
                    start_date,
                    end_date
                ): project
                for project in projects
            }
            
            for future in as_completed(future_to_project):
                project = future_to_project[future]
                try:
                    data = future.result()
                    project_data[project['id']] = data
                except Exception as e:
                    logger.error(f"Failed to fetch data for project {project['id']}: {e}")
                    project_data[project['id']] = {
                        'merge_requests': [],
                        'commits': [],
                        'pipelines': [],
                        'issues': [],
                        'contributors': []
                    }
        
        return project_data
    
    def _fetch_project_data(
        self,
        project_id: int,
        start_date: str,
        end_date: str
    ) -> Dict[str, Any]:
        """
        Fetch all data for a single project.
        
        Args:
            project_id: Project ID
            start_date: ISO 8601 start date
            end_date: ISO 8601 end date
        
        Returns:
            Dictionary with project data
        """
        data = {
            'merge_requests': [],
            'commits': [],
            'pipelines': [],
            'issues': [],
            'contributors': []
        }
        
        try:
            # Fetch merge requests
            data['merge_requests'] = self.gitlab.get_merge_requests(
                project_id,
                created_after=start_date,
                created_before=end_date
            )
            
            # Fetch commits
            data['commits'] = self.gitlab.get_commits(
                project_id,
                since=start_date,
                until=end_date
            )
            
            # Fetch pipelines
            data['pipelines'] = self.gitlab.get_pipelines(
                project_id,
                updated_after=start_date,
                updated_before=end_date
            )
            
            # Fetch issues
            data['issues'] = self.gitlab.get_issues(
                project_id,
                created_after=start_date,
                created_before=end_date
            )
            
            # Fetch contributors (all-time, not filtered by date)
            data['contributors'] = self.gitlab.get_contributors(project_id)
            
        except GitLabClientError as e:
            logger.warning(f"Error fetching data for project {project_id}: {e}")
        
        return data
    
    def _aggregate_merge_requests(
        self,
        project_data: Dict[int, Dict],
        projects: List[Dict]
    ) -> MergeRequestMetrics:
        all_mrs = []
        for data in project_data.values():
            all_mrs.extend(data.get('merge_requests', []))

        total = len(all_mrs)
        opened = len([mr for mr in all_mrs if mr.get('state') == 'opened'])
        merged_count = len([mr for mr in all_mrs if mr.get('state') == 'merged'])
        closed = len([mr for mr in all_mrs if mr.get('state') == 'closed'])

        # Calculate average time to merge
        merge_times = []
        for mr in all_mrs:
            if mr.get('state') == 'merged' and mr.get('created_at') and mr.get('merged_at'):
                try:
                    from app.utils.date_utils import parse_iso8601, hours_between
                    created_dt = parse_iso8601(mr['created_at'])
                    merged_dt = parse_iso8601(mr['merged_at'])
                    merge_times.append(hours_between(created_dt, merged_dt))
                except Exception:
                    pass

        avg_time_to_merge = sum(merge_times) / len(merge_times) if merge_times else 0.0
        approval_rate = merged_count / total if total > 0 else 0.0

        # Per-project breakdown
        by_project = []
        project_map = {p['id']: p for p in projects}

        for project_id, data in project_data.items():
            mrs = data.get('merge_requests', [])
            if mrs:
                project_name = project_map.get(project_id, {}).get(
                    'name', f'Project {project_id}'
                )
                by_project.append({
                    'project_id': project_id,
                    'project_name': project_name,
                    'total': len(mrs),
                    'opened': len([mr for mr in mrs if mr.get('state') == 'opened']),
                    'merged': len([mr for mr in mrs if mr.get('state') == 'merged'])
                })

        by_project.sort(key=lambda x: x['total'], reverse=True)

        return MergeRequestMetrics(
            total=total,
            opened=opened,
            merged=merged_count,
            closed=closed,
            avg_time_to_merge_hours=round(avg_time_to_merge, 1),
            approval_rate=round(approval_rate, 3),
            by_project=by_project[:10]
        )

    
    def _aggregate_commits(
        self,
        project_data: Dict[int, Dict],
        projects: List[Dict],
        period: str
    ) -> CommitMetrics:
        """Aggregate commit metrics across projects"""
        all_commits = []
        for data in project_data.values():
            all_commits.extend(data.get('commits', []))
        
        total = len(all_commits)
        
        # Calculate days in period
        period_days = {
            '24h': 1,
            '7d': 7,
            '30d': 30
        }
        days = period_days.get(period, 7)
        avg_per_day = total / days if days > 0 else 0.0
        
        # Count unique authors
        authors = set()
        for commit in all_commits:
            author_email = commit.get('author_email')
            if author_email:
                authors.add(author_email)
        
        # Top projects by commits
        top_projects = []
        project_map = {p['id']: p for p in projects}
        
        for project_id, data in project_data.items():
            commits = data.get('commits', [])
            if commits:
                project_name = project_map.get(project_id, {}).get('name', f'Project {project_id}')
                top_projects.append({
                    'project_id': project_id,
                    'project_name': project_name,
                    'commits': len(commits)
                })
        
        top_projects.sort(key=lambda x: x['commits'], reverse=True)
        
        # Hourly distribution
        hourly = [0] * 24
        for commit in all_commits:
            if commit.get('created_at'):
                try:
                    from app.utils.date_utils import parse_iso8601
                    dt = parse_iso8601(commit['created_at'])
                    hourly[dt.hour] += 1
                except:
                    pass
        
        return CommitMetrics(
            total=total,
            avg_per_day=round(avg_per_day, 1),
            unique_authors=len(authors),
            top_projects=top_projects[:10],
            hourly_distribution=hourly
        )
    
    def _aggregate_pipelines(
        self,
        project_data: Dict[int, Dict],
        projects: List[Dict]
    ) -> PipelineMetrics:
        """Aggregate pipeline metrics across projects"""
        all_pipelines = []
        for data in project_data.values():
            all_pipelines.extend(data.get('pipelines', []))
        
        total = len(all_pipelines)
        success = len([p for p in all_pipelines if p.get('status') == 'success'])
        failed = len([p for p in all_pipelines if p.get('status') == 'failed'])
        canceled = len([p for p in all_pipelines if p.get('status') == 'canceled'])
        skipped = len([p for p in all_pipelines if p.get('status') == 'skipped'])
        
        success_rate = success / total if total > 0 else 0.0
        
        # Calculate average duration
        durations = []
        for pipeline in all_pipelines:
            duration = pipeline.get('duration')
            if duration:
                durations.append(duration)
        
        avg_duration = sum(durations) / len(durations) if durations else 0.0
        avg_duration_minutes = avg_duration / 60  # Convert to minutes
        
        # Most failed projects
        project_failures = {}
        project_map = {p['id']: p for p in projects}
        
        for project_id, data in project_data.items():
            pipelines = data.get('pipelines', [])
            failed_count = len([p for p in pipelines if p.get('status') == 'failed'])
            if failed_count > 0:
                project_name = project_map.get(project_id, {}).get('name', f'Project {project_id}')
                project_failures[project_name] = failed_count
        
        most_failed = [
            {'project_name': name, 'failed_count': count}
            for name, count in sorted(project_failures.items(), key=lambda x: x[1], reverse=True)[:10]
        ]
        
        return PipelineMetrics(
            total=total,
            success=success,
            failed=failed,
            canceled=canceled,
            skipped=skipped,
            success_rate=round(success_rate, 3),
            avg_duration_minutes=round(avg_duration_minutes, 1),
            most_failed_projects=most_failed
        )
    
    def _aggregate_issues(
        self,
        project_data: Dict[int, Dict],
        projects: List[Dict]
    ) -> IssueMetrics:
        """Aggregate issue metrics across projects"""
        all_issues = []
        for data in project_data.values():
            all_issues.extend(data.get('issues', []))
        
        opened = len([i for i in all_issues if i.get('state') == 'opened'])
        closed = len([i for i in all_issues if i.get('state') == 'closed'])
        
        total_open = opened  # Approximate (issues opened in this period)
        close_rate = closed / (opened + closed) if (opened + closed) > 0 else 0.0
        
        # Calculate average time to close
        close_times = []
        for issue in all_issues:
            if issue.get('state') == 'closed' and issue.get('created_at') and issue.get('closed_at'):
                try:
                    from app.utils.date_utils import parse_iso8601, hours_between
                    created = parse_iso8601(issue['created_at'])
                    closed_dt = parse_iso8601(issue['closed_at'])
                    close_times.append(hours_between(created, closed_dt))
                except:
                    pass
        
        avg_time_to_close = sum(close_times) / len(close_times) if close_times else 0.0
        
        return IssueMetrics(
            opened=opened,
            closed=closed,
            total_open=total_open,
            close_rate=round(close_rate, 3),
            avg_time_to_close_hours=round(avg_time_to_close, 1)
        )
    
    def _aggregate_contributors(
        self,
        project_data: Dict[int, Dict],
        projects: List[Dict]
    ) -> ContributorMetrics:
        """Aggregate contributor metrics across projects"""
        all_contributors = {}
        
        # Collect all contributors
        for data in project_data.values():
            for contributor in data.get('contributors', []):
                email = contributor.get('email')
                if email:
                    if email not in all_contributors:
                        all_contributors[email] = {
                            'name': contributor.get('name', email),
                            'email': email,
                            'commits': 0
                        }
                    all_contributors[email]['commits'] += contributor.get('commits', 0)
        
        total_active = len(all_contributors)
        
        # Top contributors
        top_contributors = sorted(
            all_contributors.values(),
            key=lambda x: x['commits'],
            reverse=True
        )[:10]
        
        # Calculate contribution distribution (bus factor)
        if top_contributors:
            total_commits = sum(c['commits'] for c in all_contributors.values())
            top_10_commits = sum(c['commits'] for c in top_contributors)
            top_10_percent = top_10_commits / total_commits if total_commits > 0 else 0.0
        else:
            top_10_percent = 0.0
        
        return ContributorMetrics(
            total_active=total_active,
            new_contributors=0,  # Would need historical data
            top_contributors=top_contributors,
            contribution_distribution={'top_10_percent': round(top_10_percent, 3)}
        )
    
    def _aggregate_projects(
        self,
        projects: List[Dict],
        project_data: Dict[int, Dict]
    ) -> ProjectMetrics:
        """Aggregate project metrics"""
        total_active = 0
        project_list = []
        
        for project in projects:
            project_id = project['id']
            data = project_data.get(project_id, {})
            
            # Count as active if has any activity
            has_activity = (
                len(data.get('commits', [])) > 0 or
                len(data.get('merge_requests', [])) > 0 or
                len(data.get('pipelines', [])) > 0
            )
            
            if has_activity:
                total_active += 1
                project_list.append({
                    'id': project_id,
                    'name': project.get('name', ''),
                    'commits': len(data.get('commits', [])),
                    'merge_requests': len(data.get('merge_requests', [])),
                    'pipelines': len(data.get('pipelines', [])),
                    'issues': len(data.get('issues', [])),
                    'last_activity': project.get('last_activity_at', '')
                })
        
        # Sort by commits
        project_list.sort(key=lambda x: x['commits'], reverse=True)
        
        return ProjectMetrics(
            total_active=total_active,
            new_projects=0,  # Would need historical data
            projects=project_list[:20]  # Top 20
        )
    
    def _add_trends(
        self,
        period: str,
        mr_metrics: MergeRequestMetrics,
        commit_metrics: CommitMetrics,
        pipeline_metrics: PipelineMetrics,
        issue_metrics: IssueMetrics
    ):
        """Add trend calculations by comparing to previous period"""
        try:
            prev_start, prev_end = get_previous_period_dates(period)
            
            # Simplified: fetch previous period totals
            # In production, this would use cached data
            prev_cache_key = self.cache.get_cache_key(
                'metrics_summary',
                self.group_id,
                f'{period}_prev'
            )
            
            prev_data = self.cache.get(prev_cache_key)
            
            if prev_data:
                # Calculate trends
                mr_metrics.trend = calculate_trend(
                    mr_metrics.total,
                    prev_data['metrics']['merge_requests']['total']
                )
                commit_metrics.trend = calculate_trend(
                    commit_metrics.total,
                    prev_data['metrics']['commits']['total']
                )
                pipeline_metrics.trend = calculate_trend(
                    pipeline_metrics.success_rate,
                    prev_data['metrics']['pipelines']['success_rate']
                )
                issue_metrics.trend = calculate_trend(
                    issue_metrics.opened,
                    prev_data['metrics']['issues']['opened']
                )
            else:
                # No previous data, mark as stable
                stable_trend = TrendData(direction='stable', percentage=0.0)
                mr_metrics.trend = stable_trend
                commit_metrics.trend = stable_trend
                pipeline_metrics.trend = stable_trend
                issue_metrics.trend = stable_trend
        
        except Exception as e:
            logger.warning(f"Failed to calculate trends: {e}")
