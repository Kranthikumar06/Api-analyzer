/**
 * PromptTester.jsx
 * ----------------
 * Real-time prompt testing interface with model selection, response display,
 * token usage breakdown, and updated strength score.
 */

import React, { useEffect, useMemo, useRef, useState } from 'react'
import ScoreRing from './ScoreRing'
import './PromptTester.css'

function TokenMeter({ label, value, color }) {
    return (
        <div className="pt-token-box glass-card">
            <div className="metric-card-label">{label}</div>
            <div className="metric-card-value" style={{ color, fontSize: 22 }}>{value.toLocaleString()}</div>
        </div>
    )
}

export default function PromptTester({
    prompt, setPrompt,
    selectedModel, setSelectedModel,
    models,
    onTest, loading,
    testResult,
    provider,
}) {
    const [modelMenuOpen, setModelMenuOpen] = useState(false)
    const menuRef = useRef(null)
    const result = testResult?.result
    const score = testResult?.strength_score

    const selectedModelLabel = useMemo(() => {
        if (!selectedModel) return 'Auto-select (default)'
        const modelInfo = models.find((item) => item.id === selectedModel)
        return modelInfo ? `${modelInfo.name} — ${modelInfo.id}` : selectedModel
    }, [models, selectedModel])

    useEffect(() => {
        const handleDocumentClick = (event) => {
            if (menuRef.current && !menuRef.current.contains(event.target)) {
                setModelMenuOpen(false)
            }
        }

        document.addEventListener('mousedown', handleDocumentClick)
        return () => document.removeEventListener('mousedown', handleDocumentClick)
    }, [])

    return (
        <div className="pt-wrapper glass-card fade-in-up">
            <div className="section-title">🧪 Real-Time Prompt Tester</div>

            <div className="pt-body">
                {/* Left: input */}
                <div className="pt-input-col">
                    {/* Model selector */}
                    <div className="input-group">
                        <label className="input-label">Model</label>
                        <div className="pt-model-select" ref={menuRef}>
                            <button
                                id="model-select"
                                type="button"
                                className="input-field pt-model-trigger"
                                onClick={() => setModelMenuOpen((prev) => !prev)}
                                aria-expanded={modelMenuOpen}
                                aria-haspopup="listbox"
                            >
                                <span className="pt-model-trigger-text">{selectedModelLabel}</span>
                                <span className="pt-model-caret">▾</span>
                            </button>

                            {modelMenuOpen && (
                                <div className="pt-model-menu" role="listbox">
                                    <button
                                        type="button"
                                        className={`pt-model-option ${selectedModel === '' ? 'active' : ''}`}
                                        onClick={() => {
                                            setSelectedModel('')
                                            setModelMenuOpen(false)
                                        }}
                                    >
                                        Auto-select (default)
                                    </button>
                                    {models.map((m) => (
                                        <button
                                            key={m.id}
                                            type="button"
                                            className={`pt-model-option ${selectedModel === m.id ? 'active' : ''}`}
                                            onClick={() => {
                                                setSelectedModel(m.id)
                                                setModelMenuOpen(false)
                                            }}
                                        >
                                            {m.name} — {m.id}
                                        </button>
                                    ))}
                                </div>
                            )}
                        </div>
                    </div>

                    {/* Prompt */}
                    <div className="input-group" style={{ flex: 1 }}>
                        <label className="input-label">Prompt</label>
                        <textarea
                            id="prompt-input"
                            className="input-field textarea-field pt-textarea"
                            placeholder={`Ask ${provider?.name || 'the AI'} anything…`}
                            value={prompt}
                            onChange={(e) => setPrompt(e.target.value)}
                            rows={6}
                        />
                    </div>

                    <button
                        id="test-prompt-btn"
                        className="btn btn-success btn-full"
                        onClick={onTest}
                        disabled={loading || !prompt.trim()}
                    >
                        {loading ? (
                            <>
                                <span className="spinner" style={{ borderTopColor: '#fff' }} />
                                Sending prompt…
                            </>
                        ) : (
                            <>
                                <span>▶</span>
                                Run Prompt Test
                            </>
                        )}
                    </button>
                </div>

                {/* Right: result */}
                <div className="pt-result-col">
                    {!result && !loading && (
                        <div className="pt-empty">
                            <div className="pt-empty-icon">💬</div>
                            <p>Run a prompt to see the AI response here.</p>
                        </div>
                    )}

                    {loading && (
                        <div className="pt-empty">
                            <span className="spinner" style={{ width: 36, height: 36, borderWidth: 3 }} />
                            <p style={{ color: 'var(--text-muted)', marginTop: 12 }}>Awaiting response…</p>
                        </div>
                    )}

                    {result && !loading && (
                        <div className="pt-result fade-in-up">
                            {/* Status & latency */}
                            <div className="pt-result-meta">
                                <span className={`badge ${result.success ? 'badge-success' : 'badge-danger'}`}>
                                    {result.success ? '✓ Success' : '✗ Failed'}
                                </span>
                                <span className="badge badge-info">{result.latency_ms.toFixed(0)} ms</span>
                                {result.model_used && (
                                    <span className="badge badge-purple">{result.model_used}</span>
                                )}
                            </div>

                            {/* Response text or error */}
                            {result.success ? (
                                <div className="response-box">{result.response_text}</div>
                            ) : (
                                <div className="pt-error-box">
                                    <span>⚠️</span>
                                    <span>{result.error}</span>
                                </div>
                            )}

                            {/* Token usage */}
                            {result.success && (
                                <div className="pt-tokens grid-3">
                                    <TokenMeter label="Prompt Tokens" value={result.token_usage.prompt_tokens} color="var(--accent)" />
                                    <TokenMeter label="Response Tokens" value={result.token_usage.completion_tokens} color="var(--purple)" />
                                    <TokenMeter label="Total Tokens" value={result.token_usage.total_tokens} color="var(--success)" />
                                </div>
                            )}

                            {/* Prompt score */}
                            {score && (
                                <div className="pt-score-mini">
                                    <div className="section-title" style={{ marginBottom: 8 }}>Prompt Test Score</div>
                                    <ScoreRing score={score} />
                                </div>
                            )}
                        </div>
                    )}
                </div>
            </div>
        </div>
    )
}
