/**
 * LoadingOverlay.jsx
 * ------------------
 * Full-width animated skeleton shown while validation is running.
 */

import React from 'react'
import './LoadingOverlay.css'

export default function LoadingOverlay() {
    return (
        <div className="loverlay fade-in-up">
            <div className="loverlay-banner glass-card">
                <span className="spinner" style={{ width: 28, height: 28, borderWidth: 3 }} />
                <div className="loverlay-text">
                    <strong>Analyzing API key…</strong>
                    <p>Validating credentials, detecting provider, listing models, and computing strength score.</p>
                </div>
            </div>

            {/* Skeleton cards */}
            <div className="loverlay-skeletons">
                {[1, 2, 3].map((i) => (
                    <div key={i} className="glass-card loverlay-skeleton-card">
                        <div className="shimmer-line" style={{ width: '40%', marginBottom: 16 }} />
                        <div className="shimmer-line" style={{ width: '100%', marginBottom: 10 }} />
                        <div className="shimmer-line" style={{ width: '80%', marginBottom: 10 }} />
                        <div className="shimmer-line" style={{ width: '60%' }} />
                    </div>
                ))}
            </div>
        </div>
    )
}
