import { TimeSelector } from './components/TimeSelector.js';
import { MetricCard } from './components/MetricCard.js';
import { ProjectTable } from './components/ProjectTable.js';
import { ContributorTable } from './components/ContributorTable.js';
// Main Vue Application
export const { createApp } = Vue;

const app = createApp({
    delimiters: ['[[', ']]'],  // ← ADD THIS LINE HERE!
    data() {
        return {
            selectedPeriod: '7d',
            metrics: null,
            groupName: null,
            loading: false,
            error: null,
            lastUpdated: null,
            charts: {
                commit: null,
                pipeline: null,
                mr: null,
                issue: null
            }
        };
    },
    computed: {
        topProjects() {
            if (!this.metrics || !this.metrics.projects) return [];
            return this.metrics.projects.projects || [];
        },
        topContributors() {
            if (!this.metrics || !this.metrics.contributors) return [];
            return this.metrics.contributors.top_contributors || [];
        }
    },
    methods: {
        async fetchMetrics() {
            this.loading = true;
            this.error = null;

            try {
                const response = await fetch(`/api/v1/metrics/overview?period=${this.selectedPeriod}`);
                console.log('HTTP status:', response.status);
                
                if (!response.ok) {
                    const text = await response.text();
                    console.error('API error body:', text);
                    throw new Error(`HTTP ${response.status}: ${response.statusText}`);
                }

                const data = await response.json();
                console.log(data); // <--- פה תראה מה מגיע

                this.metrics = data.metrics;
                this.groupName = data.group_name;
                this.lastUpdated = new Date();
                // Wait for Vue to update DOM, then render charts
                this.$nextTick(() => {
                    this.renderCharts();
                });

            } catch (err) {
                console.error('Failed to fetch metrics:', err);
                this.error = err.message || 'Failed to load dashboard data';
            } finally {
                this.loading = false;
            }
        },

        async refreshData() {
            await this.fetchMetrics();
        },

        async changePeriod(period) {
            this.selectedPeriod = period;
            await this.fetchMetrics();
        },

        formatTime(date) {
            const now = new Date();
            const diff = Math.floor((now - date) / 1000);

            if (diff < 60) return 'just now';
            if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
            if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
            return date.toLocaleTimeString();
        },

        renderCharts() {
            if (!this.metrics) return;

            this.renderCommitChart();
            this.renderPipelineChart();
            this.renderMRChart();
            this.renderIssueChart();
        },

        renderCommitChart() {
            const ctx = document.getElementById('commitChart');
            if (!ctx) return;

            if (this.charts.commit) {
                this.charts.commit.destroy();
            }

            const hourlyData = this.metrics.commits.hourly_distribution || Array(24).fill(0);
            const hours = Array.from({ length: 24 }, (_, i) => `${i}:00`);

            this.charts.commit = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: hours,
                    datasets: [{
                        label: 'Commits',
                        data: hourlyData,
                        backgroundColor: 'rgba(167, 139, 250, 0.5)',
                        borderColor: 'rgba(167, 139, 250, 1)',
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false },
                        tooltip: {
                            backgroundColor: 'rgba(10, 10, 10, 0.9)',
                            titleColor: '#e8e8e8',
                            bodyColor: '#a8a8a8',
                            borderColor: '#2a2a2a',
                            borderWidth: 1
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            grid: { color: 'rgba(42, 42, 42, 0.5)' },
                            ticks: { color: '#6a6a6a' }
                        },
                        x: {
                            grid: { display: false },
                            ticks: { 
                                color: '#6a6a6a',
                                maxRotation: 45,
                                minRotation: 45
                            }
                        }
                    }
                }
            });
        },

        renderPipelineChart() {
            const ctx = document.getElementById('pipelineChart');
            if (!ctx) return;

            if (this.charts.pipeline) {
                this.charts.pipeline.destroy();
            }

            const data = this.metrics.pipelines;

            this.charts.pipeline = new Chart(ctx, {
                type: 'doughnut',
                data: {
                    labels: ['Success', 'Failed', 'Canceled', 'Skipped'],
                    datasets: [{
                        data: [data.success, data.failed, data.canceled || 0, data.skipped || 0],
                        backgroundColor: [
                            'rgba(74, 222, 128, 0.8)',
                            'rgba(248, 113, 113, 0.8)',
                            'rgba(251, 146, 60, 0.8)',
                            'rgba(168, 168, 168, 0.8)'
                        ],
                        borderWidth: 2,
                        borderColor: '#1a1a1a'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: {
                                color: '#a8a8a8',
                                padding: 15,
                                font: { size: 12 }
                            }
                        },
                        tooltip: {
                            backgroundColor: 'rgba(10, 10, 10, 0.9)',
                            titleColor: '#e8e8e8',
                            bodyColor: '#a8a8a8',
                            borderColor: '#2a2a2a',
                            borderWidth: 1
                        }
                    }
                }
            });
        },

        renderMRChart() {
            const ctx = document.getElementById('mrChart');
            if (!ctx) return;

            if (this.charts.mr) {
                this.charts.mr.destroy();
            }

            const data = this.metrics.merge_requests;

            this.charts.mr = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: ['Opened', 'Merged', 'Closed'],
                    datasets: [{
                        label: 'Merge Requests',
                        data: [data.opened, data.merged, data.closed],
                        backgroundColor: [
                            'rgba(96, 165, 250, 0.5)',
                            'rgba(74, 222, 128, 0.5)',
                            'rgba(248, 113, 113, 0.5)'
                        ],
                        borderColor: [
                            'rgba(96, 165, 250, 1)',
                            'rgba(74, 222, 128, 1)',
                            'rgba(248, 113, 113, 1)'
                        ],
                        borderWidth: 2
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false },
                        tooltip: {
                            backgroundColor: 'rgba(10, 10, 10, 0.9)',
                            titleColor: '#e8e8e8',
                            bodyColor: '#a8a8a8',
                            borderColor: '#2a2a2a',
                            borderWidth: 1
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            grid: { color: 'rgba(42, 42, 42, 0.5)' },
                            ticks: { color: '#6a6a6a' }
                        },
                        x: {
                            grid: { display: false },
                            ticks: { color: '#6a6a6a' }
                        }
                    }
                }
            });
        },

        renderIssueChart() {
            const ctx = document.getElementById('issueChart');
            if (!ctx) return;

            if (this.charts.issue) {
                this.charts.issue.destroy();
            }

            const data = this.metrics.issues;

            this.charts.issue = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: ['Opened', 'Closed', 'Open'],
                    datasets: [{
                        label: 'Issues',
                        data: [data.opened, data.closed, data.total_open],
                        borderColor: 'rgba(251, 146, 60, 1)',
                        backgroundColor: 'rgba(251, 146, 60, 0.1)',
                        fill: true,
                        tension: 0.4,
                        borderWidth: 2,
                        pointBackgroundColor: 'rgba(251, 146, 60, 1)',
                        pointBorderColor: '#1a1a1a',
                        pointBorderWidth: 2,
                        pointRadius: 5
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false },
                        tooltip: {
                            backgroundColor: 'rgba(10, 10, 10, 0.9)',
                            titleColor: '#e8e8e8',
                            bodyColor: '#a8a8a8',
                            borderColor: '#2a2a2a',
                            borderWidth: 1
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            grid: { color: 'rgba(42, 42, 42, 0.5)' },
                            ticks: { color: '#6a6a6a' }
                        },
                        x: {
                            grid: { display: false },
                            ticks: { color: '#6a6a6a' }
                        }
                    }
                }
            });
        }
    },

    mounted() {
        this.fetchMetrics();
        
        // Auto-refresh every 5 minutes
        setInterval(() => {
            this.fetchMetrics();
        }, 5 * 60 * 1000);
    }
});

// Register components
app.component('time-selector', TimeSelector);
app.component('metric-card', MetricCard);
app.component('project-table', ProjectTable);
app.component('contributor-table', ContributorTable);

// Mount app
app.mount('#app');
