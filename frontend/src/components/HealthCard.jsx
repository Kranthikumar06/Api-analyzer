/**
 * HealthCard.jsx
 * --------------
 * Displays provider info, key validation status, latency, and status code.
 */

import React from 'react'
import './HealthCard.css'

function ProviderLogo({ logo, name }) {
    const isImagePath = typeof logo === 'string' && (logo.startsWith('/') || /^https?:\/\//i.test(logo))

    if (isImagePath) {
        return <img className="health-provider-icon-img" src={logo} alt={`${name} logo`} />
    }

    return <span className="health-provider-icon">{logo}</span>
}

function LatencyBadge({ ms }) {
    let cls = 'badge-success'
    let label = 'Fast'
    if (ms > 2000) { cls = 'badge-danger'; label = 'Slow' }
    else if (ms > 800) { cls = 'badge-warning'; label = 'OK' }
    return (
        <span className={`badge ${cls}`}>
            {label} · {ms.toFixed(0)} ms
        </span>
    )
}

export default function HealthCard({ provider, health }) {
    const isValid = health.is_valid

    return (
        <div className="health-card glass-card fade-in-up">
            <div className="section-title">🏥 Health Status</div>

            {/* Provider banner */}
            <div className="health-provider" style={{ '--pc': provider.color }}>
                <ProviderLogo logo={provider.logo} name={provider.name} />
                <div>
                    <div className="health-provider-name">{provider.name}</div>
                    <div className="health-provider-slug">/{provider.slug}</div>
                </div>
                <div className="health-provider-status">
                    <span className={`badge ${isValid ? 'badge-success' : 'badge-danger'}`}>
                        {isValid ? '✓ Valid' : '✗ Invalid'}
                    </span>
                </div>
            </div>

            {/* Metrics grid */}
            <div className="health-metrics grid-2">
                <div className="metric-card glass-card">
                    <div className="metric-card-label">Latency</div>
                    <div className="metric-card-value" style={{ color: health.latency_ms > 2000 ? 'var(--danger)' : health.latency_ms > 800 ? 'var(--warning)' : 'var(--success)' }}>
                        {health.latency_ms.toFixed(0)}
                        <span style={{ fontSize: 14, color: 'var(--text-muted)', fontWeight: 400 }}> ms</span>
                    </div>
                    <LatencyBadge ms={health.latency_ms} />
                </div>

                <div className="metric-card glass-card">
                    <div className="metric-card-label">HTTP Status</div>
                    <div className="metric-card-value" style={{ color: health.status_code === 200 ? 'var(--success)' : 'var(--danger)' }}>
                        {health.status_code ?? '—'}
                    </div>
                    <span className={`badge ${health.status_code === 200 ? 'badge-success' : 'badge-danger'}`}>
                        {health.status_code === 200 ? 'OK' : health.status_code === 401 ? 'Unauthorized' : health.status_code === 429 ? 'Rate Limited' : 'Error'}
                    </span>
                </div>
            </div>

            {/* Message */}
            <div className={`health-message ${isValid ? 'health-message-ok' : 'health-message-err'}`}>
                <span>{isValid ? '✅' : '❌'}</span>
                <span>{health.message}</span>
            </div>
        </div>
    )
}
