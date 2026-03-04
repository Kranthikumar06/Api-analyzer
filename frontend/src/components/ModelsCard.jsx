/**
 * ModelsCard.jsx
 * --------------
 * Lists all available models for the validated provider with
 * capability tags, context window, and model selection for prompt tests.
 */

import React, { useState } from 'react'
import './ModelsCard.css'

const CAP_COLORS = {
    chat: '#4f9cf9',
    vision: '#a78bfa',
    function_calling: '#34d399',
    fast: '#fbbf24',
    embeddings: '#fb923c',
    audio: '#f472b6',
    transcription: '#f472b6',
    image_generation: '#f43f5e',
    text_generation: '#60a5fa',
    text2text: '#a3e635',
    summarization: '#a3e635',
    long_context: '#34d399',
    complex_reasoning: '#e879f9',
    instruction_following: '#4ade80',
    similarity: '#fb923c',
    analysis: '#818cf8',
}

function CapTag({ cap }) {
    const color = CAP_COLORS[cap] || '#8a9bbf'
    return (
        <span
            className="tag"
            style={{ color, borderColor: `${color}40`, background: `${color}15` }}
        >
            {cap.replace(/_/g, ' ')}
        </span>
    )
}

export default function ModelsCard({ models, selectedModel, setSelectedModel }) {
    const [search, setSearch] = useState('')

    const filtered = models.filter(
        (m) =>
            m.name.toLowerCase().includes(search.toLowerCase()) ||
            m.id.toLowerCase().includes(search.toLowerCase())
    )

    return (
        <div className="models-card glass-card fade-in-up">
            <div className="models-header">
                <span className="section-title" style={{ marginBottom: 0 }}>
                    🤖 Available Models
                    <span className="badge badge-info">{models.length}</span>
                </span>
                <input
                    className="input-field models-search"
                    placeholder="Search models…"
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                />
            </div>

            {filtered.length === 0 ? (
                <p className="models-empty">No models found.</p>
            ) : (
                <div className="models-list">
                    {filtered.map((m) => (
                        <div
                            key={m.id}
                            id={`model-${m.id.replace(/[^a-z0-9]/gi, '-')}`}
                            className={`model-item ${selectedModel === m.id ? 'model-item-selected' : ''}`}
                            onClick={() => setSelectedModel(selectedModel === m.id ? '' : m.id)}
                            title="Click to select for prompt testing"
                        >
                            <div className="model-item-info">
                                <div className="model-item-name">{m.name}</div>
                                <div className="model-item-id">{m.id}</div>
                                <div className="model-item-caps" style={{ marginTop: 6 }}>
                                    {m.capabilities.map((c) => (
                                        <CapTag key={c} cap={c} />
                                    ))}
                                    {m.context_window && (
                                        <span className="tag" style={{ color: 'var(--text-muted)' }}>
                                            {(m.context_window / 1000).toFixed(0)}k ctx
                                        </span>
                                    )}
                                </div>
                            </div>
                            {selectedModel === m.id && (
                                <span className="badge badge-success">Selected</span>
                            )}
                        </div>
                    ))}
                </div>
            )}
        </div>
    )
}
