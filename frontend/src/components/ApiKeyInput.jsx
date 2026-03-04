/**
 * ApiKeyInput.jsx
 * ---------------
 * Secure API key input with visibility toggle, provider detection preview,
 * and validation submit button.
 */

import React, { useState } from 'react'
import './ApiKeyInput.css'

const PROVIDER_HINTS = [
    { prefix: 'sk-or-v1-', name: 'OpenRouter', color: '#7c3aed', icon: 'OR' },
    { prefix: 'sk-proj-', name: 'OpenAI', color: '#10a37f', icon: '/chatgpt.png' },
    { prefix: 'sk-ant-', name: 'Anthropic', color: '#c17217', icon: '/generative-image.png' },
    { prefix: 'AIza', name: 'Google Gemini', color: '#4285f4', icon: '/ai.png' },
    { prefix: 'gsk_', name: 'Groq', color: '#f97316', icon: 'GQ' },
    { prefix: 'hf_', name: 'Hugging Face', color: '#ff9d00', icon: '🤗' },
]

function detectProviderHint(key) {
    return PROVIDER_HINTS.find((p) => key.startsWith(p.prefix)) || null
}

export default function ApiKeyInput({ apiKey, setApiKey, onValidate, loading, onReset, hasResult }) {
    const [visible, setVisible] = useState(false)
    const [iconFailed, setIconFailed] = useState(false)
    const hint = detectProviderHint(apiKey)

    const handleKeyDown = (e) => {
        if (e.key === 'Enter' && !loading && apiKey.trim()) onValidate()
    }

    return (
        <div className="akey-wrapper glass-card">
            <div className="akey-header">
                <span className="section-title" style={{ marginBottom: 0 }}>🔑 API Key</span>
                {hint && (
                    <div className="akey-provider-hint" style={{ '--pc': hint.color }}>
                        {hint.icon.startsWith('/') ? (
                            <img src={hint.icon} alt={`${hint.name} icon`} className="akey-provider-hint-icon" />
                        ) : (
                            <span>{hint.icon}</span>
                        )}
                        <span>{hint.name} detected</span>
                    </div>
                )}
            </div>

            <div className="akey-input-row">
                <div className="akey-input-wrap">
                    <input
                        id="api-key-input"
                        type={visible ? 'text' : 'password'}
                        className="input-field mono akey-input"
                        placeholder="Paste your API key here"
                        value={apiKey}
                        onChange={(e) => setApiKey(e.target.value)}
                        onKeyDown={handleKeyDown}
                        autoComplete="off"
                        spellCheck={false}
                    />
                    <button
                        className="akey-eye-btn"
                        onClick={() => {
                            setVisible((v) => !v)
                            setIconFailed(false)
                        }}
                        type="button"
                        title={visible ? 'Hide key' : 'Show key'}
                        aria-label="Toggle key visibility"
                    >
                        {iconFailed ? (
                            <span className="akey-eye-fallback">{visible ? '🙈' : '👁️'}</span>
                        ) : (
                            <img
                                src={visible ? '/hide.png' : '/view.png'}
                                alt={visible ? 'Hide key' : 'Show key'}
                                className="akey-eye-icon"
                                onError={() => setIconFailed(true)}
                            />
                        )}
                    </button>
                </div>

                <button
                    id="validate-btn"
                    className="btn btn-primary"
                    onClick={onValidate}
                    disabled={loading || !apiKey.trim()}
                >
                    {loading ? (
                        <>
                            <span className="spinner" />
                            Analyzing…
                        </>
                    ) : (
                        <>
                            <span>⚡</span>
                            Analyze Key
                        </>
                    )}
                </button>

                {hasResult && (
                    <button className="btn btn-secondary" onClick={onReset}>
                        Reset
                    </button>
                )}
            </div>

            <p className="akey-hint-text">
                Your API key is never stored — all requests are made in real-time.
            </p>
        </div>
    )
}
