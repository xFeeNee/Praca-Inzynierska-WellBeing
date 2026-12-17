import { useState, type FormEvent } from 'react'
import { analyzeJournalEntry, ApiError, type AnalyzeEntryResponse } from '../services/journalApi'
import { ArrowIcon, MoodIcon } from './Icons'

const MAX_ENTRY_LENGTH = 8000

const moods = [
  { value: 'negatywny', label: 'Słaby' },
  { value: 'neutralny', label: 'Taki sobie' },
  { value: 'pozytywny', label: 'Dobry' },
]

export function JournalForm({ onAnalyzed }: { onAnalyzed?: (r: AnalyzeEntryResponse) => void }) {
  const [content, setContent] = useState('')
  const [mood, setMood] = useState('')
  const [energy, setEnergy] = useState('')
  const [stress, setStress] = useState('')
  const [sleep, setSleep] = useState('')
  const [body, setBody] = useState('')
  const [help, setHelp] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const contextCount = [stress, body, help].filter(value => value.trim()).length

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (loading) return

    setError('')
    if (![content, mood, energy, stress, sleep, body, help].some(value => value.trim())) {
      setError('Napisz kilka słów albo uzupełnij jedno z pozostałych pól.')
      return
    }
    const parts: string[] = []
    if (mood || energy || stress || sleep || body || help) {
      parts.push('CHECKIN')
      if (mood) parts.push(`nastrój: ${mood}`)
      if (energy) parts.push(`energia: ${energy}`)
      if (stress) parts.push(`największy stres: ${stress}`)
      if (sleep) parts.push(`sen: ${sleep}`)
      if (body) parts.push(`w ciele czuję: ${body}`)
      if (help) parts.push(`co może pomóc: ${help}`)
      parts.push('')
    }
    parts.push(content)
    const payloadContent = parts.join('\n')
    if (payloadContent.length > MAX_ENTRY_LENGTH) {
      setError('Wpis i dodatkowe odpowiedzi mogą mieć łącznie do 8 000 znaków. Skróć tekst i spróbuj ponownie.')
      return
    }
    setLoading(true)
    try {
      const response = await analyzeJournalEntry({ content: payloadContent })
      onAnalyzed?.(response)
    } catch (error) {
      if (error instanceof ApiError && error.status === 429) {
        setError('Zbyt wiele prób analizy. Odczekaj chwilę i spróbuj ponownie. Wpis nadal jest w formularzu.')
      } else if (error instanceof ApiError && error.status === 413) {
        setError('Wpis jest za długi. Skróć tekst i spróbuj ponownie.')
      } else if (error instanceof ApiError && error.status === 503) {
        setError('Analiza jest chwilowo niedostępna. Wpis nadal jest w formularzu.')
      } else if (error instanceof TypeError) {
        setError('Nie udało się połączyć z serwerem. Wpis nadal jest w formularzu.')
      } else {
        setError('Nie udało się przeanalizować wpisu. Spróbuj ponownie. Wpis nadal jest w formularzu.')
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <form className="journal-form" onSubmit={handleSubmit}>
      <fieldset disabled={loading} aria-busy={loading} className="form-fields">
        <fieldset className="mood-field">
          <legend className="field-label">Twój nastrój</legend>
          <div className="mood-options">
            {moods.map(({ value, label }) => {
              const selected = mood === value

              return (
                <button
                  key={value}
                  type="button"
                  aria-pressed={selected}
                  className={`mood-option mood-${value}${selected ? ' is-selected' : ''}`}
                  onClick={() => setMood(selected ? '' : value)}
                >
                  <MoodIcon mood={value} />
                  <span>{label}</span>
                  <span className="selection-dot" aria-hidden="true" />
                </button>
              )
            })}
          </div>
        </fieldset>

        <div className="writing-field">
          <label htmlFor="content" className="field-label">Czym zajęte są dziś Twoje myśli?</label>
          <textarea
            id="content"
            className="journal-textarea"
            value={content}
            maxLength={MAX_ENTRY_LENGTH}
            onChange={event => setContent(event.target.value)}
            rows={5}
            placeholder="Możesz opisać coś, co Cię dziś ucieszyło, zmartwiło albo po prostu zapadło Ci w pamięć."
            aria-describedby="character-count"
          />
          <div className="writing-meta">
            <span id="character-count" className={content.length > 7500 ? 'near-limit' : ''}>
              {content.length.toLocaleString('pl-PL')} / 8 000 znaków
            </span>
          </div>
        </div>

        <div className="daily-context">
          <div>
            <label htmlFor="energy" className="field-label">Ile masz dziś siły?</label>
            <div className="select-wrap">
              <select id="energy" value={energy} onChange={event => setEnergy(event.target.value)}>
                <option value="">Wybierz</option>
                <option value="niska">Mało</option>
                <option value="średnia">Średnio</option>
                <option value="wysoka">Dużo</option>
              </select>
            </div>
          </div>
          <div>
            <label htmlFor="sleep" className="field-label">Jak Ci się spało?</label>
            <div className="select-wrap">
              <select id="sleep" value={sleep} onChange={event => setSleep(event.target.value)}>
                <option value="">Wybierz</option>
                <option value="zły">Słabo</option>
                <option value="średni">Średnio</option>
                <option value="dobry">Dobrze</option>
              </select>
            </div>
          </div>
        </div>

        <details className="context-disclosure">
          <summary>
            <span className="disclosure-plus" aria-hidden="true" />
            <span>Dodatkowe pytania</span>
            <span className="optional-label">{contextCount ? `${contextCount} z 3` : 'Opcjonalnie'}</span>
          </summary>
          <div className="extra-context">
            <div>
              <label htmlFor="stress" className="field-label">Co Cię dziś obciąża?</label>
              <textarea
                id="stress"
                value={stress}
                maxLength={MAX_ENTRY_LENGTH}
                onChange={event => setStress(event.target.value)}
                rows={2}
                placeholder="Np. Jutrzejsza rozmowa o pracę..."
              />
            </div>
            <div>
              <label htmlFor="body" className="field-label">Co czujesz w ciele?</label>
              <textarea
                id="body"
                value={body}
                maxLength={MAX_ENTRY_LENGTH}
                onChange={event => setBody(event.target.value)}
                rows={2}
                placeholder="Np. Zmęczenie fizyczne..."
              />
            </div>
            <div>
              <label htmlFor="help" className="field-label">Co mogłoby Ci pomóc?</label>
              <textarea
                id="help"
                value={help}
                maxLength={MAX_ENTRY_LENGTH}
                onChange={event => setHelp(event.target.value)}
                rows={2}
                placeholder="Np. włączenie ulubionej playlisty..."
              />
            </div>
          </div>
        </details>

        <div className="submit-row">
          <button type="submit" className="button-primary" disabled={loading}>
            {loading ? (
              <><span className="loading-ring" aria-hidden="true" /> Trwa analiza</>
            ) : (
              <>Przeanalizuj wpis <ArrowIcon /></>
            )}
          </button>
        </div>
      </fieldset>

      <div className="form-feedback" aria-live="polite" aria-atomic="true">
        {loading && <p className="loading-message">To może potrwać chwilę. Zostaw tę kartę otwartą.</p>}
      </div>
      {error && <p className="form-error" role="alert">{error}</p>}

      <section className="privacy-note" aria-label="Informacja o danych">
        <h3>Anonimowość i dane</h3>
        <p>
          Nie musisz zakładać konta. Aplikacja nie zapisuje wpisu ani wyniku w bazie danych.
          Tekst jest przetwarzany przez serwer tylko na czas żądania. Adres IP jest przez chwilę
          trzymany w pamięci w celu ograniczania nadużyć. Gdy włączona jest analiza OpenAI, treść
          trafia do OpenAI; dostawca informuje, że dane API mogą być przechowywane w logach
          monitorowania nadużyć do 30 dni. Przed wysłaniem aplikacja usuwa rozpoznane e-maile,
          telefony i linki, ale nie gwarantuje pełnej anonimizacji. Nie wpisuj danych, które
          pozwolą Cię rozpoznać.
        </p>
      </section>
      <p className="form-disclaimer">Narzędzie do refleksji. Analiza nie jest diagnozą ani poradą medyczną.</p>
    </form>
  )
}
