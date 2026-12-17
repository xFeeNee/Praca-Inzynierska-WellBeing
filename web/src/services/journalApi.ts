/// <reference types="vite/client" />

// Default to same-origin when VITE_API_BASE is not provided (works when SPA is served by the backend)
const API_BASE = (import.meta.env.VITE_API_BASE as string) ?? ''

export type AnalyzeEntryResponse = {
  sentiment: string
  recommendation: string
  is_crisis: boolean
  crisis_message: string | null
  summary: string
  emotions: string[]
  intensity: number
  stressors: string[]
  protective_factors: string[]
  next_steps: string[]
  confidence: number
  provider_used: string
  personal_snippet: string | null
  exercise_title: string
  exercise_steps: string[]
  reflection_question: string | null
  support_message: string
}

export class ApiError extends Error {
  constructor(public readonly status: number, message: string) {
    super(message)
    this.name = 'ApiError'
  }
}

export async function analyzeJournalEntry(payload: { content: string }): Promise<AnalyzeEntryResponse> {
  const res = await fetch(`${API_BASE}/api/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })

  if (!res.ok) {
    let message = ''
    try {
      const body = await res.json() as { detail?: unknown }
      if (typeof body.detail === 'string') message = body.detail
    } catch {
      // Fall back to the generic localized message in the form.
    }
    throw new ApiError(res.status, message || 'API error')
  }

  return res.json()
}
