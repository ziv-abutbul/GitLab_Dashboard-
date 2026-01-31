// Contributor Table Component
export const ContributorTable = {
    name: 'ContributorTable',
    props: {
        contributors: {
            type: Array,
            default: () => []
        }
    },
    template: `
        <div class="data-table">
            <table v-if="contributors.length > 0">
                <thead>
                    <tr>
                        <th class="text-left">Contributor</th>
                        <th class="text-center">Commits</th>
                        <th class="text-right">Contribution</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="(contributor, index) in displayContributors" :key="contributor.email">
                        <td class="contributor-name">
                            <span :class="['rank', getRankClass(index)]">{{ index + 1 }}</span>
                            <div class="contributor-info">
                                <div class="name">{{ contributor.name }}</div>
                                <div class="email">{{ contributor.email }}</div>
                            </div>
                        </td>
                        <td class="text-center">
                            <span class="badge badge-purple">{{ contributor.commits }}</span>
                        </td>
                        <td class="text-right">
                            <div class="progress-bar">
                                <div class="progress-fill" :style="{ width: getPercentage(contributor.commits) + '%' }"></div>
                            </div>
                        </td>
                    </tr>
                </tbody>
            </table>
            <div v-else class="empty-state">
                <p>No contributor data available</p>
            </div>
        </div>
    `,
    computed: {
        displayContributors() {
            return this.contributors.slice(0, 10);
        },
        maxCommits() {
            if (this.contributors.length === 0) return 0;
            return Math.max(...this.contributors.map(c => c.commits));
        }
    },
    methods: {
        getRankClass(index) {
            if (index === 0) return 'rank-gold';
            if (index === 1) return 'rank-silver';
            if (index === 2) return 'rank-bronze';
            return '';
        },
        getPercentage(commits) {
            if (this.maxCommits === 0) return 0;
            return (commits / this.maxCommits) * 100;
        }
    }
};

// Styles
const style = document.createElement('style');
style.textContent = `
.contributor-name {
    display: flex;
    align-items: center;
    gap: var(--spacing-sm);
}

.contributor-info {
    display: flex;
    flex-direction: column;
    gap: 0.125rem;
}

.contributor-info .name {
    font-weight: 500;
    color: var(--text-primary);
}

.contributor-info .email {
    font-size: 0.75rem;
    color: var(--text-muted);
    font-family: var(--font-mono);
}

.rank-gold {
    background: linear-gradient(135deg, #ffd700, #ffed4e);
    color: #000;
}

.rank-silver {
    background: linear-gradient(135deg, #c0c0c0, #e8e8e8);
    color: #000;
}

.rank-bronze {
    background: linear-gradient(135deg, #cd7f32, #e5a55d);
    color: #000;
}

.progress-bar {
    width: 100px;
    height: 8px;
    background: var(--bg-tertiary);
    border-radius: 4px;
    overflow: hidden;
    margin-left: auto;
}

.progress-fill {
    height: 100%;
    background: linear-gradient(90deg, var(--accent-purple), var(--accent-blue));
    transition: width 0.5s ease;
}
`;
document.head.appendChild(style);
