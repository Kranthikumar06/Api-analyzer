/**
 * ErrorBanner.jsx
 * ---------------
 * Dismissable error banner shown when API calls fail.
 */

import React from 'react'
import './ErrorBanner.css'

export default function ErrorBanner({ message, onDismiss }) {
    if (!message) return null
    return (
        <div className="error-banner fade-in-up">
            <span className="error-banner-icon">⚠️</span>
            <div className="error-banner-body">
                <strong>Error</strong>
                <p>{message}</p>
            </div>
            {onDismiss && (
                <button className="error-banner-close" onClick={onDismiss} aria-label="Dismiss">✕</button>
            )}
        </div>
    )
}
