import { useRef, useState, type FormEvent, type ReactNode } from 'react'
import { gsap, useGSAP } from '../lib/gsap'
import { profile } from '../data/profile'
import { sendMessage } from '../lib/sendMessage'
import { SectionLabel } from '../components/ui/SectionLabel'
import { Chrome } from '../components/ui/Chrome'
import { useReducedMotion } from '../hooks/useMediaQuery'

const icons: Record<string, ReactNode> = {
  GitHub: (
    <path d="M12 2a10 10 0 0 0-3.16 19.49c.5.09.68-.22.68-.48v-1.7c-2.78.6-3.37-1.34-3.37-1.34-.45-1.16-1.11-1.47-1.11-1.47-.91-.62.07-.6.07-.6 1 .07 1.53 1.03 1.53 1.03.9 1.52 2.34 1.08 2.91.83.09-.65.35-1.08.63-1.33-2.22-.25-4.55-1.11-4.55-4.94 0-1.09.39-1.98 1.03-2.68-.1-.25-.45-1.27.1-2.64 0 0 .84-.27 2.75 1.02a9.6 9.6 0 0 1 5 0c1.91-1.29 2.75-1.02 2.75-1.02.55 1.37.2 2.39.1 2.64.64.7 1.03 1.59 1.03 2.68 0 3.84-2.34 4.68-4.57 4.93.36.31.68.92.68 1.85v2.75c0 .27.18.58.69.48A10 10 0 0 0 12 2Z" />
  ),
  LinkedIn: (
    <path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5ZM3 9.75h4v11H3v-11Zm7 0h3.8v1.5h.05c.53-1 1.83-2.05 3.77-2.05 4.03 0 4.78 2.65 4.78 6.1v5.45h-4v-4.84c0-1.15-.02-2.64-1.6-2.64-1.62 0-1.86 1.26-1.86 2.56v4.92h-4v-11Z" />
  ),
  Email: <path d="M3 5h18v14H3V5Zm2 2v.4l7 4.6 7-4.6V7H5Zm14 2.8-7 4.6-7-4.6V17h14V9.8Z" />,
}

/*
 * mailto: opens whatever app the OS has registered for email (on some machines
 * that's a different browser). Gmail's web compose opens in a new tab of the
 * browser the visitor is already using. A plain mailto link stays available.
 */
const gmailCompose = (subject = '', body = '') =>
  `https://mail.google.com/mail/?view=cm&fs=1&to=${encodeURIComponent(profile.email)}` +
  (subject ? `&su=${encodeURIComponent(subject)}` : '') +
  (body ? `&body=${encodeURIComponent(body)}` : '')

const mailto = (subject: string, body: string) =>
  `mailto:${profile.email}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`

const EMPTY = { name: '', email: '', message: '' }
type Status = 'idle' | 'sending' | 'sent' | 'failed'

export function Contact() {
  const section = useRef<HTMLElement>(null)
  const reduced = useReducedMotion()
  const [copied, setCopied] = useState(false)
  const [form, setForm] = useState(EMPTY)
  const [status, setStatus] = useState<Status>('idle')

  useGSAP(
    () => {
      if (reduced) return
      const tl = gsap.timeline({ scrollTrigger: { trigger: section.current, start: 'top bottom-=180', once: true } })
      tl.from('[data-contact-line] > span', { yPercent: 110, rotateX: -60, stagger: 0.12, duration: 1.3 })
        .from('[data-contact-fade]', { y: 30, opacity: 0, stagger: 0.08, duration: 1 }, '-=0.9')
        .from('[data-contact-card]', { x: 60, opacity: 0, duration: 1.3 }, '<')
    },
    { scope: section, dependencies: [reduced] },
  )

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(profile.email)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch {
      window.open(gmailCompose(), '_blank', 'noopener')
    }
  }

  // the same message as a normal email, for visitors who prefer that or when sending fails
  const subject = form.name ? `Portfolio message from ${form.name}` : 'Portfolio message'
  const body = form.message && `${form.message}\n\n${[form.name, form.email].filter(Boolean).join(', ')}`

  const edit = (part: Partial<typeof EMPTY>) => {
    setForm({ ...form, ...part })
    if (status !== 'sending') setStatus('idle')
  }

  const submit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    if (status === 'sending') return
    const el = e.currentTarget
    const message = { name: form.name.trim(), email: form.email.trim(), message: form.message.trim() }
    if (!message.name || !message.message) {
      // only spaces: empty the field, so the browser points at it
      setForm(message)
      requestAnimationFrame(() => el.reportValidity())
      return
    }
    if (!profile.formKey) {
      window.open(gmailCompose(subject, body), '_blank', 'noopener')
      return
    }
    setStatus('sending')
    const sent = await sendMessage(profile.formKey, message, new FormData(el).has('botcheck'))
    if (sent) setForm(EMPTY)
    setStatus(sent ? 'sent' : 'failed')
  }

  const direct = Boolean(profile.formKey)
  const link = 'text-soft underline decoration-white/30 underline-offset-2 hover:text-white'
  const gmail = (
    <a href={gmailCompose(subject, body)} target="_blank" rel="noreferrer" className={link}>
      Gmail
    </a>
  )
  const mailApp = (
    <a href={mailto(subject, body)} className={link}>
      mail app
    </a>
  )

  const field =
    'w-full rounded-xl border border-white/10 bg-white/[0.03] px-4 py-3 text-[15px] text-white placeholder:text-mute/70 outline-none transition-colors focus:border-flame/70 focus:bg-white/[0.05]'

  return (
    <section ref={section} id="contact" className="relative section-top overflow-hidden bg-ink pb-12">
      <div className="pointer-events-none absolute -left-64 top-1/4 h-[760px] w-[760px] bg-[radial-gradient(closest-side,rgba(255,59,31,0.13),rgba(255,59,31,0.05)_45%,transparent)]" />
      {/* the glow is taller than the section: fade it out so it doesn't end in a hard line above the footer */}
      <div className="pointer-events-none absolute inset-x-0 bottom-0 h-64 bg-gradient-to-t from-ink to-transparent" />
      <div className="relative mx-auto grid max-w-[1400px] gap-10 px-5 md:px-10 lg:grid-cols-12 lg:gap-16">
        <div className="lg:col-span-6">
          <div data-contact-fade>
            <SectionLabel index="07">{profile.availability}</SectionLabel>
          </div>
          <h2 className="mt-6 font-display text-[clamp(2.6rem,5.6vw,5.6rem)] font-extrabold uppercase leading-[0.9] tracking-[-0.035em]" style={{ perspective: '600px' }}>
            <span data-contact-line className="-mb-[0.1em] block pb-[0.16em] [overflow-y:clip]">
              <Chrome text="Let's build" className="block origin-bottom" />
            </span>
            <span data-contact-line className="-mb-[0.1em] block pb-[0.16em] pr-[0.12em] [overflow-y:clip]">
              <span className="ember-gradient block origin-bottom italic">Intelligent</span>
            </span>
            <span data-contact-line className="-mb-[0.1em] block pb-[0.16em] [overflow-y:clip]">
              <span className="block origin-bottom">
                <Chrome text="Systems" />
                <span className="text-ember">.</span>
              </span>
            </span>
          </h2>
          <p data-contact-fade className="mt-8 max-w-md text-[15px] leading-relaxed text-soft md:text-base">
            Open to full-time roles in full stack development, edge AI and computer vision. Tell me what you are building.
          </p>
          <div data-contact-fade className="mt-9 flex flex-wrap gap-3">
            <a
              href={gmailCompose()}
              target="_blank"
              rel="noreferrer"
              className="group inline-flex items-center gap-3 rounded-full bg-gradient-to-r from-ember to-flame px-6 py-3.5 text-sm font-semibold text-white shadow-[0_10px_40px_-10px_rgba(255,59,31,0.7)] transition-transform hover:-translate-y-0.5"
            >
              Send an email
              <span className="transition-transform group-hover:translate-x-1">→</span>
            </a>
            <button
              type="button"
              onClick={copy}
              className="inline-flex items-center gap-2 rounded-full border border-white/15 px-6 py-3.5 text-sm font-semibold text-white transition-colors hover:border-white/40"
            >
              <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
                <rect x="9" y="9" width="11" height="11" rx="2" />
                <path d="M5 15V5a1 1 0 0 1 1-1h10" />
              </svg>
              <span aria-live="polite">{copied ? 'Copied!' : 'Copy email'}</span>
            </button>
          </div>
        </div>

        <div data-contact-card className="lg:col-span-6">
          <div className="rounded-3xl border border-white/[0.08] bg-gradient-to-b from-white/[0.05] to-white/[0.01] p-6 md:p-8">
            <dl className="grid gap-6 sm:grid-cols-2">
              <div className="sm:col-span-2">
                <dt className="mono-label !text-[10px]">Email</dt>
                <dd className="mt-1.5 break-all font-display text-lg font-semibold text-white md:text-xl">{profile.email}</dd>
              </div>
              <div>
                <dt className="mono-label !text-[10px]">Based in</dt>
                <dd className="mt-1.5 text-white">{profile.basedIn}</dd>
              </div>
              <div>
                <dt className="mono-label !text-[10px]">Focus</dt>
                <dd className="mt-1.5 text-white">{profile.focus}</dd>
              </div>
              <div className="sm:col-span-2">
                <dt className="mono-label !text-[10px]">Elsewhere</dt>
                <dd className="mt-3 flex gap-2.5">
                  {profile.socials.filter((s) => !('placeholder' in s)).map((s) => (
                    <a
                      key={s.label}
                      href={s.href}
                      target={s.href.startsWith('http') ? '_blank' : undefined}
                      rel="noreferrer"
                      aria-label={s.label}
                      title={s.handle}
                      className="flex h-11 w-11 items-center justify-center rounded-full border border-white/10 text-soft transition-colors hover:border-ember hover:text-white"
                    >
                      <svg viewBox="0 0 24 24" className="h-[18px] w-[18px]" fill="currentColor" aria-hidden="true">
                        {icons[s.label]}
                      </svg>
                    </a>
                  ))}
                </dd>
              </div>
            </dl>

            <form onSubmit={submit} className="mt-8 space-y-3 border-t border-white/[0.08] pt-8">
              <div className="grid gap-3 sm:grid-cols-2">
                <label className="block">
                  <span className="sr-only">Your name</span>
                  <input
                    required
                    name="name"
                    autoComplete="name"
                    placeholder="Your name"
                    maxLength={100}
                    readOnly={status === 'sending'}
                    value={form.name}
                    onChange={(e) => edit({ name: e.target.value })}
                    className={field}
                  />
                </label>
                <label className="block">
                  <span className="sr-only">Your email</span>
                  <input
                    required
                    type="email"
                    name="email"
                    autoComplete="email"
                    placeholder="Your email"
                    maxLength={200}
                    readOnly={status === 'sending'}
                    value={form.email}
                    onChange={(e) => edit({ email: e.target.value })}
                    className={field}
                  />
                </label>
              </div>
              <label className="block">
                <span className="sr-only">Message</span>
                <textarea
                  required
                  name="message"
                  rows={4}
                  placeholder="What are you building?"
                  maxLength={5000}
                  readOnly={status === 'sending'}
                  value={form.message}
                  onChange={(e) => edit({ message: e.target.value })}
                  className={`${field} resize-none`}
                />
              </label>
              {/* visitors never see this box; a program that fills in every field gives itself away */}
              <input type="checkbox" name="botcheck" tabIndex={-1} autoComplete="off" aria-hidden="true" className="hidden" />
              {/* aria-disabled, not disabled: a disabled button would drop the keyboard focus */}
              <button
                type="submit"
                aria-disabled={status === 'sending'}
                className="w-full rounded-xl bg-white py-3.5 text-sm font-semibold text-ink transition-colors hover:bg-flame hover:text-white aria-disabled:cursor-progress aria-disabled:bg-white/60 aria-disabled:text-ink"
              >
                {!direct ? 'Compose in Gmail' : status === 'sending' ? 'Sending…' : status === 'sent' ? 'Message sent ✓' : 'Send message'}
              </button>
              <p role="status" className="min-h-8 text-center text-xs text-mute sm:min-h-4">
                {!direct ? (
                  <>Opens Gmail in a new tab with the message filled in. You can also use your {mailApp}.</>
                ) : status === 'sent' ? (
                  <span className="text-white">Thank you. Your message was sent to my inbox.</span>
                ) : status === 'failed' ? (
                  <>
                    <span className="text-flame">Your message may not have been sent.</span> Your text is still here: try again, or use {gmail} or your {mailApp}.
                  </>
                ) : (
                  <>
                    Sent to my inbox through Web3Forms. You can also use {gmail} or your {mailApp}.
                  </>
                )}
              </p>
            </form>
          </div>
        </div>
      </div>
    </section>
  )
}
