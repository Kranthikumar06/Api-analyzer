/**
 * api.js
 * ------
 * Axios instance and typed API call wrappers for the backend.
 */

import axios from 'axios'

const client = axios.create({
    baseURL: '/api',
    timeout: 45000,
    headers: { 'Content-Type': 'application/json' },
})

// Response interceptor – normalise errors
client.interceptors.response.use(
    (res) => res,
    (err) => {
        const message =
            err.response?.data?.detail ||
            err.response?.data?.error ||
            err.message ||
            'Unknown error'
        return Promise.reject(new Error(message))
    }
)

/** Validate an API key and return full ValidationResponse */
export const validateApiKey = async (apiKey) => {
    const { data } = await client.post('/validate', { api_key: apiKey })
    return data
}

/** Send a prompt test */
export const testPrompt = async ({ apiKey, provider, model, prompt }) => {
    const { data } = await client.post('/prompt-test', {
        api_key: apiKey,
        provider,
        model: model || null,
        prompt,
    })
    return data
}

/** Fetch supported providers list */
export const fetchProviders = async () => {
    const { data } = await client.get('/providers')
    return data.providers
}
