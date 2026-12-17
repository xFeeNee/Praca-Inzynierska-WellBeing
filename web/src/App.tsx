import { useEffect, useRef, useState } from 'react'
import { AnalyzeEntryResponse } from './services/journalApi'
import { JournalForm } from './components/JournalForm'
import { ArrowIcon, BrandMark, MoodIcon } from './components/Icons'

function Paragraphs({ text }: { text: string }) {
  return <>{text.split(/\n\s*\n/).filter(Boolean).map((paragraph, index) => <p key={index}>{paragraph}</p>)}</>
}

function Analysis({ analysis, onNewEntry }: { analysis: AnalyzeEntryResponse; onNewEntry: () => void }) {
  const headingRef = useRef<HTMLHeadingElement>(null)
  useEffect(() => { headingRef.current?.focus() }, [])

  return (
    <article className="journal-sheet result-sheet view-enter" aria-labelledby="result-heading">
      <p className="result-note">Wynik jest dostępny tylko w tej karcie.</p>
      <div className="result-intro">
        <div className={`result-mood mood-${analysis.sentiment}`}><MoodIcon mood={analysis.sentiment} /></div>
        <h2 ref={headingRef} tabIndex={-1} id="result-heading">Podsumowanie wpisu</h2>
      </div>
      {analysis.is_crisis && (
        <section className="crisis-panel" role="alert" aria-labelledby="crisis-heading">
          <h3 id="crisis-heading">Teraz najważniejsze jest wsparcie</h3>
          <Paragraphs text={analysis.crisis_message || analysis.recommendation} />
          <a className="emergency-call" href="tel:112">Bezpośrednie zagrożenie? Zadzwoń pod 112 <ArrowIcon /></a>
        </section>
      )}
      <section className="result-section reveal-item">
        <div className="section-heading"><h3>Nastrój i emocje</h3><span className="sentiment-tag">{analysis.sentiment}</span></div>
        <p>{analysis.summary || 'Nie udało się określić jednoznacznego nastroju.'}</p>
        {analysis.emotions.length > 0 && <div className="emotion-tags">{analysis.emotions.map((emotion, index) => <span key={`${index}-${emotion}`}>{emotion}</span>)}</div>}
      </section>
      {!analysis.is_crisis && <section className="recommendation-note reveal-item"><h3 className="eyebrow">Co może Ci teraz pomóc</h3><Paragraphs text={analysis.recommendation} /></section>}
      {!analysis.is_crisis && analysis.exercise_steps?.length > 0 && (
        <details className="exercise-panel" open>
          <summary><span><span className="eyebrow">Ćwiczenie</span><strong>{analysis.exercise_title}</strong></span><span className="disclosure-plus" aria-hidden="true" /></summary>
          <ol>{analysis.exercise_steps.map((step, index) => <li key={index}>{step}</li>)}</ol>
          <p className="exercise-permission">Możesz pominąć ćwiczenie lub przerwać w dowolnym momencie.</p>
        </details>
      )}
      {analysis.next_steps.length > 0 && (
        <section className="result-section steps-section reveal-item">
          <h3>{analysis.is_crisis ? 'Sięgnij po pomoc' : 'Możesz zacząć od tego'}</h3>
          <p className="field-hint">{analysis.is_crisis ? 'Nie musisz przechodzić przez to samodzielnie.' : 'Wybierz to, co jest dziś dla Ciebie możliwe.'}</p>
          <ul className="next-steps">{analysis.next_steps.map((step, index) => <li key={`${index}-${step}`}><label><input type="checkbox" /><span className="step-check" aria-hidden="true" /><span>{step}</span></label></li>)}</ul>
        </section>
      )}
      {!analysis.is_crisis && analysis.reflection_question && (
        <section className="reflection-panel">
          <h3 className="eyebrow">Pytanie do przemyślenia</h3>
          <p>{analysis.reflection_question}</p>
        </section>
      )}
      {!analysis.is_crisis && analysis.support_message && (
        <section className="human-support">
          <h3>Nie musisz radzić sobie z tym samodzielnie</h3>
          <Paragraphs text={analysis.support_message} />
        </section>
      )}
      <div className="result-footer">
        <p className="analysis-source">{analysis.provider_used === 'heuristic' ? 'Analiza lokalna · reguły językowe' : `Odpowiedź AI · ${analysis.provider_used}`}<br />Wskazówka do refleksji, nie diagnoza.</p>
        <div className="result-actions">
          <button type="button" className="button-secondary" onClick={onNewEntry}>Nowy wpis <ArrowIcon /></button>
        </div>
      </div>
    </article>
  )
}

export default function App() {
  const [analysis, setAnalysis] = useState<AnalyzeEntryResponse | null>(null)
  const date = new Intl.DateTimeFormat('pl-PL', { day: 'numeric', month: 'long', year: 'numeric' }).format(new Date())
  const formHeadingRef = useRef<HTMLHeadingElement>(null)
  const returningToForm = useRef(false)

  useEffect(() => {
    if (!analysis && returningToForm.current) {
      formHeadingRef.current?.focus()
      returningToForm.current = false
    }
  }, [analysis])

  const handleNewEntry = () => {
    returningToForm.current = true
    setAnalysis(null)
  }

  return (
    <div className="app-shell">
      <a className="skip-link" href="#journal">Przejdź do dziennika</a>
      <header className="site-header">
        <a className="brand" href="#journal" aria-label="Wellbeing - dziennik emocji"><BrandMark /><span>wellbeing<span className="brand-dot">.</span></span></a>
        <span className="header-caption">Dziennik emocji</span>
        <span className="today-date">{date}</span>
      </header>
      <main id="journal" className="journal-layout">
        <aside className="editorial-panel">
          <h1>Trochę miejsca{' '}<br />na&nbsp;Twoje <em>myśli.</em></h1>
          <p className="editorial-description">Zapisz, jak mija Ci dzień. Analiza wpisu pomoże Ci nazwać emocje i podsunie coś do wypróbowania.</p>
        </aside>
        {analysis ? <Analysis analysis={analysis} onNewEntry={handleNewEntry} /> : (
          <section className="journal-sheet view-enter" aria-labelledby="form-heading">
            <h2 ref={formHeadingRef} tabIndex={-1} id="form-heading">Jak się dziś czujesz?</h2>
            <p className="sheet-description">Możesz zaznaczyć nastrój, napisać kilka słów albo zrobić jedno i drugie.</p>
            <JournalForm onAnalyzed={setAnalysis} />
          </section>
        )}
      </main>
      <footer className="site-footer">Wellbeing · dziennik emocji</footer>
    </div>
  )
}
