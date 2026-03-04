/**
 * ScoreRing.jsx
 * -------------
 * Animated SVG radial gauge showing the API Strength Score.
 */

import React, { useEffect, useState } from 'react'
import './ScoreRing.css'

function gradeColor(score) {
    if (score >= 90) return '#34d399'
    if (score >= 80) return '#4f9cf9'
    if (score >= 70) return '#a78bfa'
    if (score >= 60) return '#fbbf24'
    if (score >= 40) return '#fb923c'
    return '#f87171'
}

function DimBar({ label, value, color }) {
    return (
        <div className="score-dim">
            <div className="score-dim-row">
                <span className="score-dim-label">{label}</span>
                <span className="score-dim-val" style={{ color }}>{value.toFixed(0)}</span>
            </div>
            <div className="progress-bar-track">
                <div
                    className="progress-bar-fill"
                    style={{ width: `${value}%`, background: color }}
                />
            </div>
        </div>
    )
}

export default function ScoreRing({ score }) {
    const { overall, latency, reliability, capability, quota, grade, verdict } = score
    const [animated, setAnimated] = useState(0)

    useEffect(() => {
        const timer = setTimeout(() => setAnimated(overall), 80)
        return () => clearTimeout(timer)
    }, [overall])

    const R = 60
    const CIRCUMFERENCE = 2 * Math.PI * R
    const dash = (animated / 100) * CIRCUMFERENCE
    const color = gradeColor(overall)

    return (
        <div className="score-card glass-card fade-in-up">
            <div className="section-title">🏆 API Strength Score</div>

            <div className="score-main">
                {/* SVG Ring */}
                <div className="score-ring-container" style={{ width: 160, height: 160 }}>
                    <svg width={160} height={160} viewBox="0 0 160 160">
                        {/* Track */}
                        <circle
                            cx={80} cy={80} r={R}
                            fill="none"
                            stroke="rgba(255,255,255,0.06)"
                            strokeWidth={12}
                        />
                        {/* Fill */}
                        <circle
                            cx={80} cy={80} r={R}
                            fill="none"
                            stroke={color}
                            strokeWidth={12}
                            strokeLinecap="round"
                            strokeDasharray={`${CIRCUMFERENCE}`}
                            strokeDashoffset={CIRCUMFERENCE - dash}
                            transform="rotate(-90 80 80)"
                            style={{ transition: 'stroke-dashoffset 1.2s cubic-bezier(0.4,0,0.2,1)', filter: `drop-shadow(0 0 8px ${color})` }}
                        />
                    </svg>
                    <div className="score-ring-label">
                        <span className="score-ring-value" style={{ color }}>{overall.toFixed(0)}</span>
                        <span className="score-ring-unit">/100</span>
                    </div>
                </div>

                {/* Grade & Verdict */}
                <div className="score-verdict-wrap">
                    <div className="score-grade" style={{ color, borderColor: color }}>
                        Grade: {grade}
                    </div>
                    <p className="score-verdict">{verdict}</p>

                    <div className="score-dims">
                        <DimBar label="Latency" value={latency} color="#4f9cf9" />
                        <DimBar label="Reliability" value={reliability} color="#34d399" />
                        <DimBar label="Capability" value={capability} color="#a78bfa" />
                        <DimBar label="Quota" value={quota} color="#fbbf24" />
                    </div>
                </div>
            </div>
        </div>
    )
}
