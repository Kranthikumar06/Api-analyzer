/**
 * RateLimitCard.jsx
 * -----------------
 * Shows rate limit and quota information returned from the API.
 */

import React from 'react'
import './RateLimitCard.css'

function MetricBox({ label, value, unit, color }) {
    return (
        <div className="rl-metric glass-card">
            <div className="metric-card-label">{label}</div>
            <div className="metric-card-value" style={{ color }}>
                {value !== null && value !== undefined ? (
                    <>
                        {value.toLocaleString()}
                        {unit && <span className="rl-unit"> {unit}</span>}
                    </>
                ) : (
                    <span style={{ color: 'var(--text-muted)', fontSize: 16 }}>N/A</span>
                )}
            </div>
        </div>
    )
}

export default function RateLimitCard({ rateLimits }) {
    const { requests_per_minute, tokens_per_minute, requests_per_day,
        remaining_requests, remaining_tokens, source } = rateLimits

    return (
        <div className="rl-card glass-card fade-in-up">
            <div className="rl-header">
                <span className="section-title" style={{ marginBottom: 0 }}>📊 Rate Limits & Quota</span>
                <span className={`badge ${source === 'response_headers' ? 'badge-success' : 'badge-warning'}`}>
                    {source === 'response_headers' ? 'Live Data' : 'Estimated'}
                </span>
            </div>

            <div className="rl-grid">
                <MetricBox label="Requests / min" value={requests_per_minute} color="var(--accent)" />
                <MetricBox label="Tokens / min" value={tokens_per_minute} unit="tok" color="var(--purple)" />
                <MetricBox label="Requests / day" value={requests_per_day} color="var(--success)" />
                <MetricBox label="Remaining Reqs" value={remaining_requests} color="var(--warning)" />
                <MetricBox label="Remaining Tokens" value={remaining_tokens} unit="tok" color="#fb923c" />
            </div>

            {/* Quota usage bar */}
            {remaining_requests !== null && requests_per_day !== null && requests_per_day > 0 && (
                <div className="rl-quota-bar">
                    <div className="rl-quota-row">
                        <span className="metric-card-label">Daily Quota Used</span>
                        <span className="rl-quota-pct">
                            {(((requests_per_day - remaining_requests) / requests_per_day) * 100).toFixed(1)}%
                        </span>
                    </div>
                    <div className="progress-bar-track">
                        <div
                            className="progress-bar-fill"
                            style={{
                                width: `${((requests_per_day - remaining_requests) / requests_per_day) * 100}%`,
                                background: 'linear-gradient(90deg, #4f9cf9, #a78bfa)',
                            }}
                        />
                    </div>
                </div>
            )}
        </div>
    )
}
