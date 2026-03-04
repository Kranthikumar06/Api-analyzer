/**
 * HeroSection.jsx
 * ---------------
 * Landing hero: headline, subtext, supported provider chips.
 */

import React from 'react'
import './HeroSection.css'

const PROVIDERS = [
    { name: 'OpenRouter', icon: '', color: '#7c3aed' },
    { name: 'OpenAI', icon: '/chatgpt.png', color: '#10a37f' },
    { name: 'Google Gemini', icon: '/ai.png', color: '#4285f4' },
    { name: 'Anthropic Claude', icon: '/generative-image.png', color: '#c17217' },
    { name: 'Groq', icon: '', color: '#f97316' },
    { name: 'Hugging Face', icon: '🤗', color: '#ff9d00' },
]

export default function HeroSection() {
    return (
        <section className="hero">
            <div className="hero-badge">
                <span className="hero-badge-dot" />
                Your API key is never stored
            </div>

            <h1 className="hero-title">
                AI API
                <span className="hero-title-gradient"> Analyzer</span>
            </h1>

            <p className="hero-subtitle">
                Validate API keys, detect providers, monitor performance, analyze rate limits,
                and get an API Strength Score
            </p>

            <div className="hero-providers">
                {PROVIDERS.map((p) => (
                    <div key={p.name} className="hero-provider" style={{ '--pcolor': p.color }}>
                        {p.icon.startsWith('/') ? (
                            <img src={p.icon} alt={`${p.name} icon`} className="hero-provider-icon" />
                        ) : (
                            <span>{p.icon}</span>
                        )}
                        <span>{p.name}</span>
                    </div>
                ))}
            </div>

            {/* Decorative glow orbs */}
            <div className="hero-orb hero-orb-1" />
            <div className="hero-orb hero-orb-2" />
        </section>
    )
}
