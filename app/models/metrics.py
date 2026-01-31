"""
Data models for metrics.
Defines the structure of metrics returned by the API.
"""
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Any, Optional


@dataclass
class TrendData:
    """Trend information comparing current vs previous period"""
    direction: str  # 'up', 'down', 'stable'
    percentage: float
    
    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class MergeRequestMetrics:
    """Merge request metrics for a period"""
    total: int
    opened: int
    merged: int
    closed: int
    avg_time_to_merge_hours: float = 0.0
    approval_rate: float = 0.0
    trend: Optional[TrendData] = None
    by_project: List[Dict[str, Any]] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        data = asdict(self)
        if self.trend:
            data['trend'] = self.trend.to_dict()
        return data


@dataclass
class CommitMetrics:
    """Commit metrics for a period"""
    total: int
    avg_per_day: float
    unique_authors: int = 0
    trend: Optional[TrendData] = None
    top_projects: List[Dict[str, Any]] = field(default_factory=list)
    hourly_distribution: List[int] = field(default_factory=lambda: [0] * 24)
    
    def to_dict(self) -> dict:
        data = asdict(self)
        if self.trend:
            data['trend'] = self.trend.to_dict()
        return data


@dataclass
class PipelineMetrics:
    """Pipeline metrics for a period"""
    total: int
    success: int
    failed: int
    canceled: int = 0
    skipped: int = 0
    success_rate: float = 0.0
    avg_duration_minutes: float = 0.0
    trend: Optional[TrendData] = None
    most_failed_projects: List[Dict[str, Any]] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        data = asdict(self)
        if self.trend:
            data['trend'] = self.trend.to_dict()
        return data


@dataclass
class IssueMetrics:
    """Issue metrics for a period"""
    opened: int
    closed: int
    total_open: int
    close_rate: float = 0.0
    avg_time_to_close_hours: float = 0.0
    trend: Optional[TrendData] = None
    by_label: Dict[str, int] = field(default_factory=dict)
    
    def to_dict(self) -> dict:
        data = asdict(self)
        if self.trend:
            data['trend'] = self.trend.to_dict()
        return data


@dataclass
class ContributorMetrics:
    """Contributor metrics for a period"""
    total_active: int
    new_contributors: int
    top_contributors: List[Dict[str, Any]] = field(default_factory=list)
    contribution_distribution: Dict[str, float] = field(default_factory=dict)
    
    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ProjectMetrics:
    """Project metrics for a period"""
    total_active: int
    new_projects: int
    archived_projects: int = 0
    projects: List[Dict[str, Any]] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class MetricsSummary:
    """Complete metrics summary for a period"""
    group_id: str
    group_name: str
    period: str
    timestamp: str
    merge_requests: MergeRequestMetrics
    commits: CommitMetrics
    pipelines: PipelineMetrics
    issues: IssueMetrics
    contributors: ContributorMetrics
    projects: ProjectMetrics
    
    def to_dict(self) -> dict:
        return {
            'group_id': self.group_id,
            'group_name': self.group_name,
            'period': self.period,
            'timestamp': self.timestamp,
            'metrics': {
                'merge_requests': self.merge_requests.to_dict(),
                'commits': self.commits.to_dict(),
                'pipelines': self.pipelines.to_dict(),
                'issues': self.issues.to_dict(),
                'contributors': self.contributors.to_dict(),
                'projects': self.projects.to_dict()
            }
        }
