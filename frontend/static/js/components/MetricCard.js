// Metric Card Component
export const MetricCard = {
    name: 'MetricCard',
    props: {
        label: String,
        value: [String, Number],
        icon: String,
        trend: Object,
        subtitle: String,
        color: {
            type: String,
            default: 'blue'
        }
    },
    template: `
        <div :class="['metric-card', colorClass]">
            <div class="metric-icon">{{ icon }}</div>
            <div class="metric-content">
                <div class="metric-label">{{ label }}</div>
                <div class="metric-value">{{ formattedValue }}</div>
                <div class="metric-footer">
                    <div v-if="trend" :class="['metric-trend', trendClass]">
                        <span class="trend-arrow">{{ trendArrow }}</span>
                        <span class="trend-value">{{ trend.percentage }}%</span>
                    </div>
                    <div v-if="subtitle" class="metric-subtitle">{{ subtitle }}</div>
                </div>
            </div>
        </div>
    `,
    computed: {
        colorClass() {
            return `color-${this.color}`;
        },
        formattedValue() {
            if (typeof this.value === 'number') {
                return this.value.toLocaleString();
            }
            return this.value;
        },
        trendClass() {
            if (!this.trend) return '';
            return `trend-${this.trend.direction}`;
        },
        trendArrow() {
            if (!this.trend) return '';
            const arrows = {
                up: '↑',
                down: '↓',
                stable: '→'
            };
            return arrows[this.trend.direction] || '→';
        }
    }
};

// Styles
const style = document.createElement('style');
style.textContent = `
.metric-card {
    background: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: var(--radius-lg);
    padding: var(--spacing-md);
    display: flex;
    gap: var(--spacing-md);
    transition: all var(--transition-normal);
    animation: slideUp 0.4s ease-out;
    position: relative;
    overflow: hidden;
}

.metric-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: var(--accent-color);
    opacity: 0;
    transition: opacity var(--transition-normal);
}

.metric-card:hover {
    border-color: var(--border-hover);
    transform: translateY(-4px);
    box-shadow: var(--shadow-lg);
}

.metric-card:hover::before {
    opacity: 1;
}

.metric-card:nth-child(1) { animation-delay: 0.1s; }
.metric-card:nth-child(2) { animation-delay: 0.2s; }
.metric-card:nth-child(3) { animation-delay: 0.3s; }
.metric-card:nth-child(4) { animation-delay: 0.4s; }

.metric-icon {
    font-size: 2.5rem;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 64px;
    height: 64px;
    background: var(--bg-tertiary);
    border-radius: var(--radius-md);
}

.metric-content {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 0.25rem;
}

.metric-label {
    color: var(--text-secondary);
    font-size: 0.875rem;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

.metric-value {
    color: var(--text-primary);
    font-size: 2rem;
    font-weight: 700;
    font-family: var(--font-mono);
    line-height: 1;
}

.metric-footer {
    display: flex;
    align-items: center;
    gap: var(--spacing-sm);
    margin-top: auto;
}

.metric-trend {
    display: flex;
    align-items: center;
    gap: 0.25rem;
    padding: 0.25rem 0.5rem;
    border-radius: var(--radius-sm);
    font-size: 0.75rem;
    font-weight: 600;
    font-family: var(--font-mono);
}

.trend-up {
    background: rgba(74, 222, 128, 0.1);
    color: var(--accent-green);
}

.trend-down {
    background: rgba(248, 113, 113, 0.1);
    color: var(--accent-red);
}

.trend-stable {
    background: rgba(168, 168, 168, 0.1);
    color: var(--text-secondary);
}

.metric-subtitle {
    color: var(--text-muted);
    font-size: 0.75rem;
    font-family: var(--font-mono);
}

/* Color Variants */
.color-blue { --accent-color: var(--accent-blue); }
.color-purple { --accent-color: var(--accent-purple); }
.color-green { --accent-color: var(--accent-green); }
.color-orange { --accent-color: var(--accent-orange); }
.color-red { --accent-color: var(--accent-red); }

.color-blue .metric-icon { background: rgba(96, 165, 250, 0.1); }
.color-purple .metric-icon { background: rgba(167, 139, 250, 0.1); }
.color-green .metric-icon { background: rgba(74, 222, 128, 0.1); }
.color-orange .metric-icon { background: rgba(251, 146, 60, 0.1); }
.color-red .metric-icon { background: rgba(248, 113, 113, 0.1); }
`;
document.head.appendChild(style);
