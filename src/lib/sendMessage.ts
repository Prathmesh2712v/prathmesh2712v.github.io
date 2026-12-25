/*
 * Sends the contact form through Web3Forms (https://web3forms.com), which forwards it as an email
 * to the inbox the key belongs to. The key can only be used to write to that inbox, so it may be public.
 */
export type ContactMessage = { name: string; email: string; message: string }

const ENDPOINT = 'https://api.web3forms.com/submit'
const TIMEOUT = 15000

/** Resolves to true only when the service confirms the message. */
export async function sendMessage(key: string, { name, email, message }: ContactMessage, trapped: boolean) {
  const abort = new AbortController()
  const timer = setTimeout(() => abort.abort(), TIMEOUT)
  const data = new FormData()
  data.append('access_key', key)
  data.append('subject', `Portfolio message from ${name}`)
  data.append('from_name', 'Portfolio contact form')
  data.append('name', name)
  data.append('email', email) // also becomes the reply address, so answering the mail answers the visitor
  data.append('message', message)
  if (trapped) data.append('botcheck', 'on')
  try {
    // form data rather than JSON: browsers send it without asking the service for permission first
    const res = await fetch(ENDPOINT, { method: 'POST', headers: { Accept: 'application/json' }, body: data, signal: abort.signal })
    const reply: { success?: boolean } | null = await res.json().catch(() => null)
    return res.ok && reply?.success === true
  } catch {
    return false
  } finally {
    clearTimeout(timer)
  }
}
