// Project Table Component
export const ProjectTable = {
    name: 'ProjectTable',
    props: {
        projects: {
            type: Array,
            default: () => []
        }
    },
    template: `
        <div class="data-table">
            <table v-if="projects.length > 0">
                <thead>
                    <tr>
                        <th class="text-left">Project</th>
                        <th class="text-center">Commits</th>
                        <th class="text-center">MRs</th>
                        <th class="text-center">Pipelines</th>
                        <th class="text-right">Activity</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="(project, index) in displayProjects" :key="project.id">
                        <td class="project-name">
                            <span class="rank">{{ index + 1 }}</span>
                            {{ project.name }}
                        </td>
                        <td class="text-center">
                            <span class="badge badge-purple">{{ project.commits }}</span>
                        </td>
                        <td class="text-center">
                            <span class="badge badge-blue">{{ project.merge_requests }}</span>
                        </td>
                        <td class="text-center">
                            <span class="badge badge-green">{{ project.pipelines }}</span>
                        </td>
                        <td class="text-right text-muted">
                            {{ formatDate(project.last_activity) }}
                        </td>
                    </tr>
                </tbody>
            </table>
            <div v-else class="empty-state">
                <p>No project activity in this period</p>
            </div>
        </div>
    `,
    computed: {
        displayProjects() {
            return this.projects.slice(0, 10);
        }
    },
    methods: {
        formatDate(dateStr) {
            if (!dateStr) return 'N/A';
            const date = new Date(dateStr);
            const now = new Date();
            const diff = now - date;
            const hours = Math.floor(diff / (1000 * 60 * 60));
            const days = Math.floor(hours / 24);
            
            if (days > 30) return `${Math.floor(days / 30)}mo ago`;
            if (days > 0) return `${days}d ago`;
            if (hours > 0) return `${hours}h ago`;
            return 'Just now';
        }
    }
};

// Styles
const style = document.createElement('style');
style.textContent = `
.data-table {
    width: 100%;
    overflow-x: auto;
}

.data-table table {
    width: 100%;
    border-collapse: collapse;
}

.data-table thead tr {
    border-bottom: 2px solid var(--border-color);
}

.data-table th {
    padding: var(--spacing-sm);
    color: var(--text-secondary);
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

.data-table td {
    padding: var(--spacing-sm);
    border-bottom: 1px solid var(--border-color);
    color: var(--text-primary);
    font-size: 0.875rem;
}

.data-table tbody tr {
    transition: background var(--transition-fast);
}

.data-table tbody tr:hover {
    background: var(--bg-tertiary);
}

.project-name {
    display: flex;
    align-items: center;
    gap: var(--spacing-sm);
    font-weight: 500;
}

.rank {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 24px;
    height: 24px;
    background: var(--bg-tertiary);
    border-radius: 50%;
    font-size: 0.75rem;
    font-weight: 700;
    font-family: var(--font-mono);
    color: var(--text-muted);
}

.badge {
    display: inline-block;
    padding: 0.25rem 0.5rem;
    border-radius: var(--radius-sm);
    font-size: 0.75rem;
    font-weight: 600;
    font-family: var(--font-mono);
}

.badge-purple {
    background: rgba(167, 139, 250, 0.15);
    color: var(--accent-purple);
}

.badge-blue {
    background: rgba(96, 165, 250, 0.15);
    color: var(--accent-blue);
}

.badge-green {
    background: rgba(74, 222, 128, 0.15);
    color: var(--accent-green);
}

.text-left { text-align: left; }
.text-center { text-align: center; }
.text-right { text-align: right; }
.text-muted { color: var(--text-muted); font-size: 0.75rem; }

.empty-state {
    padding: var(--spacing-xl);
    text-align: center;
    color: var(--text-muted);
}
`;
document.head.appendChild(style);
