import { useState, type FormEvent } from 'react'
import { ArrowRight, BriefcaseBusiness, Eye, EyeOff, Sparkles } from 'lucide-react'
import { setAuthSession } from '../lib/api'

const API_BASE = 'http://127.0.0.1:8000/api/v1'

type AuthUser = {
  id: string
  email: string
  full_name: string
}

type AuthResponse = {
  access_token: string
  user: AuthUser
}

type Props = {
  onAuthenticated: (user: AuthUser) => void
}

export default function AuthPage({ onAuthenticated }: Props) {
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setBusy(true)
    setError('')
    try {
      const response = await fetch(`${API_BASE}/auth/${mode}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(
          mode === 'register'
            ? { full_name: fullName.trim(), email: email.trim(), password }
            : { email: email.trim(), password },
        ),
      })
      const result = await response.json()
      if (!response.ok) {
        const detail = result.detail
        throw new Error(typeof detail === 'string' ? detail : 'Please check your details and try again.')
      }

      const auth = result as AuthResponse
      setAuthSession(auth.access_token, auth.user.id)
      onAuthenticated(auth.user)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Unable to connect to NextGen Career.')
    } finally {
      setBusy(false)
    }
  }

  const switchMode = () => {
    setMode((current) => current === 'login' ? 'register' : 'login')
    setError('')
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-950 px-4 py-10">
      <div className="grid w-full max-w-5xl overflow-hidden rounded-[2rem] bg-white shadow-2xl lg:grid-cols-[1fr_0.9fr]">
        <section className="relative hidden min-h-[620px] flex-col justify-between overflow-hidden bg-gradient-to-br from-indigo-700 via-indigo-600 to-violet-700 p-10 text-white lg:flex">
          <div className="absolute -right-32 -top-20 h-96 w-96 rounded-full border-[55px] border-white/10" />
          <div className="absolute -bottom-48 -left-20 h-96 w-96 rounded-full border-[55px] border-white/10" />
          <div className="relative flex items-center gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-white/15">
              <Sparkles size={24} />
            </div>
            <div>
              <p className="text-xl font-bold">NextGen AI Career Navigator</p>
              <p className="text-sm text-indigo-100">Your career companion</p>
            </div>
          </div>
          <div className="relative max-w-md">
            <p className="mb-4 inline-flex items-center gap-2 rounded-full bg-white/15 px-3 py-1.5 text-xs font-semibold">
              <BriefcaseBusiness size={14} /> Your next opportunity starts here
            </p>
            <h1 className="text-4xl font-bold leading-tight">Build skills. Find direction. Move forward.</h1>
            <p className="mt-4 leading-7 text-indigo-100">
              Keep your resume, preparation progress, and career recommendations together in one personal workspace.
            </p>
          </div>
          <p className="relative text-xs text-indigo-100">Your account keeps your career data private to you.</p>
        </section>

        <section className="flex min-h-[620px] flex-col justify-center p-7 sm:p-12">
          <div className="mb-8 lg:hidden">
            <div className="flex items-center gap-3 text-indigo-700">
              <Sparkles size={24} />
              <span className="text-xl font-bold">NextGen Career</span>
            </div>
          </div>
          <p className="text-sm font-semibold text-indigo-600">{mode === 'login' ? 'WELCOME BACK' : 'GET STARTED'}</p>
          <h2 className="mt-2 text-3xl font-bold tracking-tight text-slate-900">
            {mode === 'login' ? 'Sign in to your account' : 'Create your account'}
          </h2>
          <p className="mt-2 text-sm text-slate-500">
            {mode === 'login' ? 'Pick up where you left off.' : 'Your resume and progress will be saved to your account.'}
          </p>

          <form onSubmit={submit} className="mt-8 space-y-5">
            {mode === 'register' && (
              <label className="block text-sm font-medium text-slate-700">
                Full name
                <input
                  autoComplete="name"
                  required
                  maxLength={120}
                  value={fullName}
                  onChange={(event) => setFullName(event.target.value)}
                  className="mt-2 w-full rounded-xl border border-slate-200 px-4 py-3 outline-none transition focus:border-indigo-500 focus:ring-4 focus:ring-indigo-100"
                  placeholder="Your name"
                />
              </label>
            )}
            <label className="block text-sm font-medium text-slate-700">
              Email address
              <input
                type="email"
                autoComplete="email"
                required
                maxLength={254}
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                className="mt-2 w-full rounded-xl border border-slate-200 px-4 py-3 outline-none transition focus:border-indigo-500 focus:ring-4 focus:ring-indigo-100"
                placeholder="you@example.com"
              />
            </label>
            <label className="block text-sm font-medium text-slate-700">
              Password
              <span className="relative mt-2 block">
                <input
                  type={showPassword ? 'text' : 'password'}
                  autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
                  required
                  minLength={mode === 'register' ? 8 : 1}
                  maxLength={128}
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  className="w-full rounded-xl border border-slate-200 px-4 py-3 pr-12 outline-none transition focus:border-indigo-500 focus:ring-4 focus:ring-indigo-100"
                  placeholder={mode === 'register' ? 'At least 8 characters' : 'Enter your password'}
                />
                <button
                  type="button"
                  onClick={() => setShowPassword((visible) => !visible)}
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                  className="absolute inset-y-0 right-0 flex items-center px-4 text-slate-400 hover:text-slate-700"
                >
                  {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                </button>
              </span>
            </label>

            {error && <p role="alert" className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">{error}</p>}

            <button
              type="submit"
              disabled={busy}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-indigo-600 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:cursor-wait disabled:opacity-60"
            >
              {busy ? 'Please wait...' : mode === 'login' ? 'Sign in' : 'Create account'}
              {!busy && <ArrowRight size={17} />}
            </button>
          </form>

          <p className="mt-7 text-center text-sm text-slate-500">
            {mode === 'login' ? 'New to NextGen Career?' : 'Already have an account?'}{' '}
            <button type="button" onClick={switchMode} className="font-semibold text-indigo-600 hover:text-indigo-800">
              {mode === 'login' ? 'Create an account' : 'Sign in'}
            </button>
          </p>
          <p className="mt-8 text-center text-xs leading-5 text-slate-400">
            This local prototype stores account data in its SQLite database. Use a unique password for this demo.
          </p>
        </section>
      </div>
    </main>
  )
}
