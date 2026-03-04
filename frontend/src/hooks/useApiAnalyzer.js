/**
 * useApiAnalyzer.js
 * -----------------
 * Central React hook that manages all state for the AI API Analyzer.
 * Exposes: validation state, prompt test state, and actions.
 */

import { useState, useCallback } from 'react'
import { validateApiKey, testPrompt } from '../services/api'

const initialValidation = {
    loading: false,
    data: null,
    error: null,
}

const initialPromptTest = {
    loading: false,
    data: null,
    error: null,
}

export function useApiAnalyzer() {
    const [apiKey, setApiKey] = useState('')
    const [validation, setValidation] = useState(initialValidation)
    const [promptTest, setPromptTest] = useState(initialPromptTest)
    const [selectedModel, setSelectedModel] = useState('')
    const [prompt, setPrompt] = useState('')

    // ── Validate ──────────────────────────────────────────────────────────────
    const runValidation = useCallback(async () => {
        if (!apiKey.trim()) return
        setValidation({ loading: true, data: null, error: null })
        setPromptTest(initialPromptTest)
        setSelectedModel('')
        try {
            const data = await validateApiKey(apiKey.trim())
            setValidation({ loading: false, data, error: null })
        } catch (err) {
            setValidation({ loading: false, data: null, error: err.message })
        }
    }, [apiKey])

    // ── Prompt Test ───────────────────────────────────────────────────────────
    const runPromptTest = useCallback(async () => {
        if (!apiKey.trim() || !prompt.trim() || !validation.data) return
        setPromptTest({ loading: true, data: null, error: null })
        try {
            const data = await testPrompt({
                apiKey: apiKey.trim(),
                provider: validation.data.provider.slug,
                model: selectedModel || null,
                prompt: prompt.trim(),
            })
            setPromptTest({ loading: false, data, error: null })
        } catch (err) {
            setPromptTest({ loading: false, data: null, error: err.message })
        }
    }, [apiKey, prompt, selectedModel, validation.data])

    // ── Reset ─────────────────────────────────────────────────────────────────
    const reset = useCallback(() => {
        setApiKey('')
        setValidation(initialValidation)
        setPromptTest(initialPromptTest)
        setSelectedModel('')
        setPrompt('')
    }, [])

    return {
        apiKey, setApiKey,
        validation,
        promptTest,
        selectedModel, setSelectedModel,
        prompt, setPrompt,
        runValidation,
        runPromptTest,
        reset,
    }
}
