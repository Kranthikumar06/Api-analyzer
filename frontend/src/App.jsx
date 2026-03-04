/**
 * App.jsx
 * -------
 * Root component. Orchestrates the full analyzer dashboard.
 */

import React from 'react'
import Navbar from './components/Navbar'
import HeroSection from './components/HeroSection'
import ApiKeyInput from './components/ApiKeyInput'
import HealthCard from './components/HealthCard'
import ScoreRing from './components/ScoreRing'
import RateLimitCard from './components/RateLimitCard'
import ModelsCard from './components/ModelsCard'
import PromptTester from './components/PromptTester'
import ErrorBanner from './components/ErrorBanner'
import LoadingOverlay from './components/LoadingOverlay'
import { useApiAnalyzer } from './hooks/useApiAnalyzer'
import './App.css'

export default function App() {
  const {
    apiKey, setApiKey,
    validation,
    promptTest,
    selectedModel, setSelectedModel,
    prompt, setPrompt,
    runValidation,
    runPromptTest,
    reset,
  } = useApiAnalyzer()

  const data = validation.data

  return (
    <div className="app-wrapper">
      <Navbar />

      <main className="main-content">
        <HeroSection />

        {/* ── API Key Input ──────────────────────────────── */}
        <ApiKeyInput
          apiKey={apiKey}
          setApiKey={setApiKey}
          onValidate={runValidation}
          loading={validation.loading}
          onReset={reset}
          hasResult={!!data}
        />

        {/* ── Error ─────────────────────────────────────── */}
        {validation.error && (
          <ErrorBanner
            message={validation.error}
            onDismiss={() => { }}
          />
        )}

        {/* ── Loading ───────────────────────────────────── */}
        {validation.loading && <LoadingOverlay />}

        {/* ── Results ───────────────────────────────────── */}
        {data && !validation.loading && (
          <div className="results-wrapper">
            {/* Top row: Health + Score */}
            <div className="results-top-row">
              <div className="results-col-left">
                <HealthCard provider={data.provider} health={data.health} />
                <RateLimitCard rateLimits={data.rate_limits} />
              </div>
              <div className="results-col-right">
                <ScoreRing score={data.strength_score} />
              </div>
            </div>

            {/* Models */}
            {data.models.length > 0 && (
              <ModelsCard
                models={data.models}
                selectedModel={selectedModel}
                setSelectedModel={setSelectedModel}
              />
            )}

            {/* Prompt Tester */}
            <PromptTester
              prompt={prompt}
              setPrompt={setPrompt}
              selectedModel={selectedModel}
              setSelectedModel={setSelectedModel}
              models={data.models}
              onTest={runPromptTest}
              loading={promptTest.loading}
              testResult={promptTest.data}
              provider={data.provider}
            />

            {promptTest.error && (
              <ErrorBanner message={promptTest.error} />
            )}
          </div>
        )}

        {/* ── Footer ────────────────────────────────────── */}
        {!data && !validation.loading && (
          <div className="app-footer-hint">
            <div className="app-footer-hint-inner glass-card">
              <div className="hint-grid">
                {[
                  { icon: '🔑', title: 'Paste API Key', desc: 'Enter any OpenRouter, OpenAI, Google, Anthropic, Groq or HuggingFace key.' },
                  { icon: '⚡', title: 'Auto-Detect', desc: 'Provider is automatically detected from key format.' },
                  { icon: '📊', title: 'Full Analysis', desc: 'Get health, models, rate limits & strength score.' },
                  { icon: '🧪', title: 'Test Prompts', desc: 'Send real prompts and track token usage live.' },
                ].map((h) => (
                  <div key={h.title} className="hint-item">
                    <span className="hint-icon">{h.icon}</span>
                    <div>
                      <div className="hint-title">{h.title}</div>
                      <div className="hint-desc">{h.desc}</div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  )
}
