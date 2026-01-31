// Time Range Selector Component
export const TimeSelector = {
    name: 'TimeSelector',
    props: {
        selected: {
            type: String,
            default: '7d'
        }
    },
    template: `
        <div class="time-selector">
            <button 
                v-for="period in periods" 
                :key="period.value"
                :class="['time-btn', { active: selected === period.value }]"
                @click="$emit('change', period.value)">
                {{ period.label }}
            </button>
        </div>
    `,
    data() {
        return {
            periods: [
                { value: '24h', label: '24h' },
                { value: '7d', label: '7d' },
                { value: '30d', label: '30d' }
            ]
        };
    }
};

// Styles
const style = document.createElement('style');
style.textContent = `
.time-selector {
    display: flex;
    gap: 0.5rem;
    background: var(--bg-tertiary);
    padding: 0.25rem;
    border-radius: var(--radius-md);
}

.time-btn {
    padding: 0.5rem 1rem;
    background: transparent;
    border: none;
    border-radius: var(--radius-sm);
    color: var(--text-secondary);
    font-size: 0.875rem;
    font-weight: 600;
    font-family: var(--font-mono);
    cursor: pointer;
    transition: all var(--transition-fast);
}

.time-btn:hover {
    color: var(--text-primary);
    background: var(--bg-card);
}

.time-btn.active {
    background: var(--gitlab-orange);
    color: white;
}
`;
document.head.appendChild(style);
