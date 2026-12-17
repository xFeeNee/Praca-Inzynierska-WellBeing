export function ArrowIcon({ back = false }: { back?: boolean }) {
  return <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" className={back ? 'icon arrow-back' : 'icon'}><path d="M5 12h14m-6-6 6 6-6 6" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" /></svg>
}

export function MoodIcon({ mood }: { mood: string }) {
  return <svg aria-hidden="true" viewBox="0 0 40 40" fill="none" className="mood-face">
    <circle cx="20" cy="20" r="16.5" stroke="currentColor" strokeWidth="1.3" />
    <circle cx="14" cy="17" r="1.25" fill="currentColor" /><circle cx="26" cy="17" r="1.25" fill="currentColor" />
    <path d={mood === 'pozytywny' ? 'M13 24c3.5 5 10.5 5 14 0' : mood === 'negatywny' ? 'M14 27c3-4 9-4 12 0' : 'M14 25h12'} stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" />
  </svg>
}

export function BrandMark() {
  return <img src="/wellbeing.svg" alt="" className="brand-mark" />
}
