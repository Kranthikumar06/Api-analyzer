/**
 * Navbar.jsx
 * ----------
 * Top navigation bar with logo, status indicator, and GitHub link.
 */

import React from 'react'
import './Navbar.css'

export default function Navbar() {
    return (
        <nav className="navbar">
            <div className="navbar-inner">
                {/* Logo */}
                <div className="navbar-logo">
                    <div className="navbar-logo-icon">
                        <img src="/flash.png" alt="Website logo" className="navbar-logo-icon-img" />
                    </div>
                    <div>
                        <div className="navbar-logo-title">AI API Analyzer</div>
                    </div>
                </div>

                {/* Center pills */}
                <div className="navbar-pills">
                    {['OpenRouter', 'OpenAI', 'Google', 'Anthropic', 'Groq', 'HuggingFace'].map((p) => (
                        <span key={p} className="navbar-pill">{p}</span>
                    ))}
                </div>

                {/* Right */}
                <div className="navbar-right">
                    <div className="status-dot-wrap">
                        <span className="status-dot" />
                        <span className="status-label">API Live</span>
                    </div>
                    <a
                        href="https://github.com/Kranthikumar06"
                        target="_blank"
                        rel="noreferrer"
                        className="navbar-social-link"
                        aria-label="GitHub"
                    >
                        <img src="/social.png" alt="GitHub" className="navbar-social-icon" />
                    </a>
                </div>
            </div>
        </nav>
    )
}
