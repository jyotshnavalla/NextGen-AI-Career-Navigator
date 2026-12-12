
import { useCallback, useEffect, useState, type ChangeEvent } from 'react'
import {
  LayoutDashboard, FileText, Brain, Code2, Video,
  BriefcaseBusiness, BookOpen, Target, Bell, Search,
  ChevronRight, Sparkles, Menu, X,
  Clock, Flame, ArrowUpRight, UploadCloud,
  CheckCircle, FileUp, LogOut
} from 'lucide-react'
import AptitudePractice from './pages/AptitudePractice'
import CodingPractice from './pages/CodingPractice'
import FindJobs from './pages/FindJobs'
import LearningPaths from './pages/LearningPaths'
import MockInterviews from './pages/MockInterviews'
import ResumeAnalyzer from './pages/ResumeAnalyzer'
import TechnicalQuizzes from './pages/TechnicalQuizzes'
import AuthPage from './pages/AuthPage'
import { apiFetch, clearAuthToken, getAuthToken } from './lib/api'

const API_BASE = 'http://127.0.0.1:8000/api/v1'

const navigation = [
  { label: 'Overview', icon: LayoutDashboard },
  { label: 'Resume Analyzer', icon: FileText },
  { label: 'Aptitude Practice', icon: Brain },
  { label: 'Technical Quizzes', icon: Code2 },
  { label: 'Coding Practice', icon: Code2 },
  { label: 'Mock Interviews', icon: Video },
  { label: 'Find Jobs', icon: BriefcaseBusiness },
  { label: 'Learning Paths', icon: BookOpen },
]

const modules = [
  { title: 'Aptitude Practice', desc: 'Quantitative, logical and verbal reasoning', icon: Brain, color: 'bg-violet-100 text-violet-700' },
  { title: 'Technical Quizzes', desc: 'Java, Python, SQL, DBMS and more', icon: Code2, color: 'bg-blue-100 text-blue-700' },
  { title: 'Coding Practice', desc: 'DSA problems and coding assessments', icon: Target, color: 'bg-emerald-100 text-emerald-700' },
  { title: 'Mock Interviews', desc: 'Practice HR and technical interviews', icon: Video, color: 'bg-orange-100 text-orange-700' },
]

type ResumeProfile = {
  name?: string
  email?: string | null
  phone?: string | null
  source_file?: string
  skills?: string[]
  education?: string[]
  experience_years?: number
  projects?: string[]
  certifications?: string[]
  target_roles?: string[]
  summary?: string
}

type DashboardSummary = {
  profile: ResumeProfile | null
  metrics: {
    career_readiness_score: number | null
    readiness_breakdown: {
      resume_completeness: number
      target_role_skill_fit: number
      learning_progress: number
      method: string
    } | null
    questions_practiced: number
    quiz_attempts: number
    aptitude_accuracy: number
    learning_streak_days: number
    study_seconds: number
  }
  learning_areas: {
    title: string
    progress: number
    note: string
  }[]
  recommended_next_steps: {
    title: string
    detail: string
    module: string
  }[]
}

type AuthUser = {
  id: string
  email: string
  full_name: string
}

function App() {
  const [active, setActive] = useState('Overview')
  const [menuOpen, setMenuOpen] = useState(false)
  const [user, setUser] = useState<AuthUser | null>(null)
  const [authChecked, setAuthChecked] = useState(() => !getAuthToken())
  const [resumeInfo, setResumeInfo] = useState<{ fileName?: string; status: string; skills: string[] } | null>(null)
  const [dashboardData, setDashboardData] = useState<DashboardSummary | null>(null)
  const [dashboardError, setDashboardError] = useState('')
  const [uploading, setUploading] = useState(false)

  const activeModule = modules.find(m => m.title === active)
  const ActiveModuleIcon = activeModule?.icon ?? Sparkles

  const loadDashboardSummary = useCallback(async () => {
    try {
      const response = await apiFetch(`${API_BASE}/dashboard/summary`)
      if (!response.ok) {
        setDashboardError('Could not load your dashboard data.')
        setResumeInfo(null)
        return
      }
      const data: DashboardSummary = await response.json()
      setDashboardData(data)
      setDashboardError('')
      setResumeInfo(data.profile ? {
        fileName: data.profile.source_file || 'resume.pdf',
        status: 'Processed and ready',
        skills: data.profile.skills || [],
      } : null)
    } catch {
      setDashboardError('Could not connect to your dashboard data. Check that the backend is running.')
    }
  }, [])

  useEffect(() => {
    const token = getAuthToken()
    if (!token) return

    let active = true
    void apiFetch(`${API_BASE}/auth/me`)
      .then(async (response) => {
        if (!response.ok) {
          clearAuthToken()
          return
        }
        const authenticatedUser = await response.json() as AuthUser
        if (active) setUser(authenticatedUser)
      })
      .catch(() => {
        clearAuthToken()
      })
      .finally(() => {
        if (active) setAuthChecked(true)
      })
    return () => { active = false }
  }, [])

  useEffect(() => {
    if (!user) return
    let active = true
    void apiFetch(`${API_BASE}/dashboard/summary`)
      .then(async (response) => {
        if (!active) return
        if (!response.ok) {
          setDashboardError('Could not load your dashboard data.')
          setResumeInfo(null)
          return
        }
        const data: DashboardSummary = await response.json()
        if (!active) return
        setDashboardData(data)
        setDashboardError('')
        setResumeInfo(data.profile ? {
          fileName: data.profile.source_file || 'resume.pdf',
          status: 'Processed and ready',
          skills: data.profile.skills || [],
        } : null)
      })
      .catch(() => {
        if (active) {
          setDashboardError('Could not connect to your dashboard data. Check that the backend is running.')
        }
      })
    return () => { active = false }
  }, [user])

  useEffect(() => {
    const handleNavigation = () => {
      setActive('Overview')
      void loadDashboardSummary()
    }
    const handleExpiredSession = () => {
      setUser(null)
      setDashboardData(null)
      setResumeInfo(null)
      setActive('Overview')
    }
    window.addEventListener('career:go-dashboard-resume', handleNavigation)
    window.addEventListener('career:auth-expired', handleExpiredSession)
    return () => {
      window.removeEventListener('career:go-dashboard-resume', handleNavigation)
      window.removeEventListener('career:auth-expired', handleExpiredSession)
    }
  }, [loadDashboardSummary])

  const navigateTo = (module: string) => {
    setActive(module)
    if (module === 'Overview') {
      void loadDashboardSummary()
    }
  }

  const metrics = dashboardData?.metrics
  const profile = dashboardData?.profile
  const formatStudyTime = (seconds: number | undefined) => {
    if (!seconds) return '0 min'
    const totalMinutes = Math.floor(seconds / 60)
    const hours = Math.floor(totalMinutes / 60)
    const minutes = totalMinutes % 60
    return hours > 0 ? `${hours}h ${minutes}m` : `${totalMinutes} min`
  }

  const handleResumeUpload = async (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (!file) return

    const formData = new FormData()
    formData.append('file', file)

    setUploading(true)
    try {
      const response = await apiFetch(`${API_BASE}/resume/upload`, {
        method: 'POST',
        body: formData,
      })
      if (!response.ok) {
        throw new Error('Upload failed')
      }
      const result = await response.json()
      setResumeInfo({
        fileName: result.profile.source_file || file.name,
        status: 'Processed and ready',
        skills: result.profile.skills || [],
      })
      await loadDashboardSummary()
    } catch {
      setResumeInfo({ fileName: file.name, status: 'Upload failed', skills: [] })
    } finally {
      setUploading(false)
      event.target.value = ''
    }
  }

  const handleSignOut = async () => {
    try {
      await apiFetch(`${API_BASE}/auth/logout`, { method: 'POST' })
    } finally {
      clearAuthToken()
      setUser(null)
      setDashboardData(null)
      setResumeInfo(null)
      setActive('Overview')
    }
  }

  if (!authChecked) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-sm font-medium text-slate-500">
        Loading your NextGen Career workspace...
      </div>
    )
  }

  if (!user) {
    return <AuthPage onAuthenticated={setUser} />
  }

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800">
      <aside className={`fixed inset-y-0 left-0 z-30 flex w-64 flex-col border-r border-slate-200 bg-white transition-transform lg:translate-x-0 ${menuOpen ? 'translate-x-0' : '-translate-x-full'}`}>
        <div className="flex h-20 items-center justify-between border-b border-slate-100 px-6">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600 text-white">
              <Sparkles size={22} />
            </div>
            <div>
              <h1 className="text-lg font-bold tracking-tight text-slate-900">NextGen <span className="text-indigo-600">Career</span></h1>
              <p className="text-xs text-slate-400">Your career companion</p>
            </div>
          </div>
          <button className="lg:hidden" onClick={() => setMenuOpen(false)}><X /></button>
        </div>

        <div className="px-4 py-6">
          <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-wider text-slate-400">Workspace</p>
          <nav className="space-y-1">
            {navigation.map(item => {
              const Icon = item.icon
              return (
                <button key={item.label} onClick={() => { navigateTo(item.label); setMenuOpen(false) }}
                  className={`flex w-full items-center gap-3 rounded-xl px-3 py-3 text-left text-sm font-medium transition ${active === item.label ? 'bg-indigo-50 text-indigo-700' : 'text-slate-500 hover:bg-slate-50 hover:text-slate-900'}`}>
                  <Icon size={19} />
                  {item.label}
                  {active === item.label && <ChevronRight size={16} className="ml-auto" />}
                </button>
              )
            })}
          </nav>
        </div>

        <div className="mt-auto border-t border-slate-100 p-4">
          <div className="rounded-2xl bg-indigo-50 p-4">
            <Sparkles size={20} className="mb-2 text-indigo-600" />
            <p className="text-sm font-semibold text-slate-800">Your next opportunity awaits!</p>
            <p className="mt-1 text-xs leading-5 text-slate-500">Build your skills and get placement ready.</p>
          </div>
          <div className="mt-4 flex items-center gap-3 px-2">
            <div className="flex h-10 w-10 items-center justify-center rounded-full bg-indigo-100 font-bold text-indigo-700">
              {user.full_name.slice(0, 2).toUpperCase()}
            </div>
            <div>
              <p className="max-w-40 truncate text-sm font-semibold">{user.full_name}</p>
            </div>
          </div>
        </div>
      </aside>

      {menuOpen && <button aria-label="Close menu" className="fixed inset-0 z-20 bg-slate-900/30 lg:hidden" onClick={() => setMenuOpen(false)} />}

      <main className="min-h-screen lg:ml-64">
        <header className="sticky top-0 z-10 flex h-20 items-center justify-between border-b border-slate-200 bg-white/90 px-5 backdrop-blur md:px-9">
          <div className="flex items-center gap-3">
            <button className="lg:hidden" onClick={() => setMenuOpen(true)}><Menu /></button>
            <div>
              <p className="text-xs text-slate-400">Workspace / {active}</p>
              <h2 className="text-lg font-bold text-slate-900">{active}</h2>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <button className="hidden rounded-xl border border-slate-200 p-2.5 text-slate-500 sm:block"><Search size={18} /></button>
            <button className="relative rounded-xl border border-slate-200 p-2.5 text-slate-500">
              <Bell size={18} /><span className="absolute right-2 top-2 h-2 w-2 rounded-full bg-red-500" />
            </button>
            <button
              onClick={() => void handleSignOut()}
              aria-label="Sign out"
              title="Sign out"
              className="inline-flex items-center gap-2 rounded-xl border border-slate-200 px-3 py-2.5 text-sm font-medium text-slate-600 hover:bg-slate-50"
            >
              <LogOut size={17} />
              <span className="hidden sm:inline">Sign out</span>
            </button>
            <div className="flex h-10 w-10 items-center justify-center rounded-full bg-indigo-600 text-sm font-bold text-white">
              {user.full_name.slice(0, 2).toUpperCase()}
            </div>
          </div>
        </header>

        <div className="mx-auto max-w-7xl space-y-7 p-5 md:p-9">
          {active === 'Overview' ? (
            <>
              <section className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-indigo-700 via-indigo-600 to-violet-600 p-7 text-white md:p-10">
                <div className="relative z-10 max-w-2xl">
                  <div className="mb-4 inline-flex items-center gap-2 rounded-full bg-white/15 px-3 py-1.5 text-xs font-medium">
                    <Sparkles size={14} /> Your AI-powered career journey
                  </div>
                  <h2 className="text-3xl font-bold leading-tight md:text-4xl">Turn your potential into your next opportunity.</h2>
                  <p className="mt-3 max-w-xl text-sm leading-6 text-indigo-100 md:text-base">Prepare smarter, strengthen your skills, improve your resume and discover opportunities — all in one place.</p>
                  <button onClick={() => navigateTo('Aptitude Practice')} className="mt-6 inline-flex items-center gap-2 rounded-xl bg-white px-5 py-3 text-sm font-semibold text-indigo-700 shadow-lg hover:bg-indigo-50">
                    Continue preparation <ArrowUpRight size={17} />
                  </button>
                </div>
                <div className="absolute -right-16 -top-24 h-80 w-80 rounded-full border-[45px] border-white/10" />
                <div className="absolute -bottom-36 right-40 h-80 w-80 rounded-full border-[45px] border-white/10" />
              </section>

              <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
                <div className="flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
                  <div>
                    <div className="mb-2 inline-flex items-center gap-2 rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
                      <UploadCloud size={14} /> Resume upload & processing
                    </div>
                    <h3 className="text-xl font-bold text-slate-900">Career profile</h3>
                    <p className="mt-1 text-sm text-slate-500">Upload your resume once and reuse it across NextGen Career modules.</p>
                  </div>
                  <label className="inline-flex cursor-pointer items-center gap-2 rounded-xl bg-indigo-600 px-4 py-3 text-sm font-semibold text-white shadow-sm hover:bg-indigo-700">
                    <FileUp size={16} />
                    {uploading ? 'Processing...' : 'Upload resume'}
                    <input type="file" accept=".pdf,.docx,.txt" className="hidden" onChange={handleResumeUpload} />
                  </label>
                </div>

                <div className="mt-5 grid gap-4 md:grid-cols-[1.5fr_1fr]">
                  <div className="rounded-2xl bg-slate-50 p-4">
                    <div className="flex items-center justify-between gap-3">
                      <div>
                        <p className="text-xs font-semibold uppercase tracking-[0.12em] text-slate-400">Current resume</p>
                        <p className="mt-2 text-sm font-semibold text-slate-800">{resumeInfo?.fileName ?? 'No resume uploaded yet'}</p>
                      </div>
                      {resumeInfo ? <CheckCircle size={18} className="text-emerald-600" /> : <Sparkles size={18} className="text-slate-400" />}
                    </div>
                    <p className="mt-3 text-sm text-slate-500">Status: {resumeInfo?.status ?? 'Waiting for upload'}</p>
                  </div>

                  <div className="rounded-2xl bg-slate-50 p-4">
                    <p className="text-xs font-semibold uppercase tracking-[0.12em] text-slate-400">Extracted skills</p>
                    <div className="mt-3 flex flex-wrap gap-2">
                      {resumeInfo?.skills && resumeInfo.skills.length > 0 ? (
                        resumeInfo.skills.map(skill => (
                          <span key={skill} className="rounded-full bg-indigo-100 px-2.5 py-1 text-xs font-medium text-indigo-700">{skill}</span>
                        ))
                      ) : (
                        <span className="text-sm text-slate-500">No profile yet</span>
                      )}
                    </div>
                  </div>
                </div>
                {profile && (
                  <div className="mt-4 rounded-2xl border border-slate-100 bg-white p-5">
                    <div className="flex flex-col gap-5 lg:flex-row lg:justify-between">
                      <div>
                        <p className="text-xs font-semibold uppercase tracking-[0.12em] text-slate-400">Resume profile</p>
                        <h4 className="mt-2 text-lg font-bold text-slate-900">{profile.name || 'Candidate'}</h4>
                        <p className="mt-1 text-sm text-slate-600">{[profile.email, profile.phone].filter(Boolean).join(' · ') || 'No contact details extracted'}</p>
                      </div>
                      <div className="flex flex-wrap gap-2 lg:max-w-2xl lg:justify-end">
                        {(profile.target_roles ?? []).map(role => (
                          <span key={role} className="h-fit rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">Target: {role}</span>
                        ))}
                      </div>
                    </div>
                    <div className="mt-4 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                      <div>
                        <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">Experience</p>
                        <p className="mt-1 text-sm text-slate-700">{profile.experience_years ?? 0} years</p>
                      </div>
                      <div>
                        <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">Education</p>
                        <p className="mt-1 text-sm text-slate-700">{profile.education?.join(', ') || 'Not detected'}</p>
                      </div>
                      <div>
                        <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">Projects</p>
                        {profile.projects?.length ? (
                          <ul className="mt-1 space-y-1 text-sm text-slate-700">{profile.projects.map((project, index) => <li key={`${index}-${project}`}>{project}</li>)}</ul>
                        ) : <p className="mt-1 text-sm text-slate-700">Not detected</p>}
                      </div>
                      <div>
                        <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">Certifications</p>
                        <p className="mt-1 text-sm text-slate-700">{profile.certifications?.join(', ') || 'Not detected'}</p>
                      </div>
                    </div>
                    {profile.summary && (
                      <p className="mt-4 border-t border-slate-100 pt-4 text-sm leading-6 text-slate-600">{profile.summary}</p>
                    )}
                  </div>
                )}
              </section>

              {dashboardError && (
                <div role="alert" className="rounded-2xl border border-amber-200 bg-amber-50 px-5 py-4 text-sm text-amber-800">{dashboardError}</div>
              )}

              <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                {[
                  {
                    label: 'Career Readiness',
                    value: metrics?.career_readiness_score == null ? (dashboardData ? 'Add resume' : '...') : `${metrics.career_readiness_score}%`,
                    note: metrics?.readiness_breakdown ? 'Resume completeness, role skill fit, and learning progress' : 'Upload a resume to calculate your profile estimate',
                    icon: Target,
                    color: 'text-indigo-600 bg-indigo-50',
                  },
                  {
                    label: 'Questions Practiced',
                    value: metrics?.questions_practiced ?? '...',
                    note: `${metrics?.quiz_attempts ?? 0} completed quiz attempts`,
                    icon: Brain,
                    color: 'text-violet-600 bg-violet-50',
                  },
                  {
                    label: 'Learning Streak',
                    value: `${metrics?.learning_streak_days ?? 0} days`,
                    note: 'Consecutive days with recorded learning activity',
                    icon: Flame,
                    color: 'text-orange-600 bg-orange-50',
                  },
                  {
                    label: 'Study Time',
                    value: formatStudyTime(metrics?.study_seconds),
                    note: 'Time recorded during completed aptitude quizzes',
                    icon: Clock,
                    color: 'text-emerald-600 bg-emerald-50',
                  },
                ].map(stat => {
                  const Icon = stat.icon
                  return (
                    <div key={stat.label} title={stat.label === 'Career Readiness' ? metrics?.readiness_breakdown?.method : undefined} className="rounded-2xl border border-slate-200 bg-white p-5">
                      <div className="flex items-center justify-between">
                        <span className={`rounded-xl p-2.5 ${stat.color}`}><Icon size={20} /></span>
                      </div>
                      <p className="mt-4 text-sm text-slate-500">{stat.label}</p>
                      <h3 className="mt-1 text-2xl font-bold text-slate-900">{stat.value}</h3>
                      <p className="mt-1 text-xs text-slate-400">{stat.note}</p>
                    </div>
                  )
                })}
              </section>

              <section>
                <div className="mb-4 flex items-center justify-between">
                  <div>
                    <h3 className="text-lg font-bold text-slate-900">Your preparation hub</h3>
                    <p className="mt-1 text-sm text-slate-500">Build the skills employers look for.</p>
                  </div>
                  <span className="text-xs font-medium text-indigo-600">4 learning areas</span>
                </div>
                <div className="grid gap-4 md:grid-cols-2">
                  {modules.map(module => {
                    const Icon = module.icon
                    const area = dashboardData?.learning_areas.find(item => item.title === module.title)
                    return (
                      <button key={module.title} onClick={() => navigateTo(module.title)} className="group rounded-2xl border border-slate-200 bg-white p-5 text-left transition hover:-translate-y-1 hover:border-indigo-200 hover:shadow-lg">
                        <div className="flex items-start justify-between">
                          <span className={`rounded-xl p-3 ${module.color}`}><Icon size={22} /></span>
                          <ChevronRight size={19} className="text-slate-300 transition group-hover:translate-x-1 group-hover:text-indigo-600" />
                        </div>
                        <h4 className="mt-4 font-bold text-slate-900">{module.title}</h4>
                        <p className="mt-1 text-sm text-slate-500">{module.desc}</p>
                        <div className="mt-5 flex items-center justify-between text-xs">
                          <span className="text-slate-400">{module.title === 'Aptitude Practice' ? 'Accuracy' : 'Recorded progress'}</span>
                          <span className="font-semibold text-slate-700">{area ? `${area.progress}%` : '...'}</span>
                        </div>
                        <div className="mt-2 h-2 overflow-hidden rounded-full bg-slate-100">
                          <div className="h-full rounded-full bg-indigo-500" style={{ width: `${area?.progress ?? 0}%` }} />
                        </div>
                        <p className="mt-2 text-xs text-slate-400">{area?.note ?? 'Loading activity...'}</p>
                      </button>
                    )
                  })}
                </div>
              </section>

              <section className="grid gap-4 lg:grid-cols-2">
                <div className="rounded-2xl border border-slate-200 bg-white p-6">
                  <div className="flex items-center justify-between">
                    <h3 className="font-bold text-slate-900">Recommended next steps</h3>
                    <Sparkles size={18} className="text-indigo-600" />
                  </div>
                  <div className="mt-5 space-y-4">
                    {(dashboardData?.recommended_next_steps ?? []).map((task, i) => (
                      <button key={`${task.module}-${task.title}`} onClick={() => navigateTo(task.module)} className="flex w-full items-start gap-3 rounded-xl p-2 text-left transition hover:bg-indigo-50">
                        <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-indigo-50 text-xs font-bold text-indigo-700">{String(i + 1).padStart(2, '0')}</span>
                        <span className="min-w-0 flex-1">
                          <span className="block text-sm font-semibold text-slate-800">{task.title}</span>
                          <span className="mt-1 block text-xs leading-5 text-slate-500">{task.detail}</span>
                        </span>
                        <ChevronRight size={17} className="mt-1 shrink-0 text-slate-400" />
                      </button>
                    ))}
                    {dashboardData && dashboardData.recommended_next_steps.length === 0 && (
                      <p className="text-sm text-slate-500">Your learning recommendations will appear here.</p>
                    )}
                  </div>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-6">
                  <h3 className="font-bold text-slate-900">Explore your career tools</h3>
                  <div className="mt-5 space-y-3">
                    {[
                      ['Resume Analyzer', 'Check resume structure and skill gaps'],
                      ['Find Jobs', 'Explore relevant job opportunities'],
                      ['Learning Paths', 'Discover courses for your goals'],
                    ].map(([name, desc]) => (
                      <button key={name} onClick={() => navigateTo(name)} className="flex w-full items-center justify-between rounded-xl bg-slate-50 p-4 text-left hover:bg-indigo-50">
                        <span><span className="block text-sm font-semibold text-slate-800">{name}</span><span className="mt-1 block text-xs text-slate-500">{desc}</span></span>
                        <ChevronRight size={18} className="text-slate-400" />
                      </button>
                    ))}
                  </div>
                </div>
              </section>
            </>
                   ) : active === 'Resume Analyzer' ? (
            <ResumeAnalyzer />
          ) : active === 'Aptitude Practice' ? (
            <AptitudePractice />
          ) : active === 'Technical Quizzes' ? (
            <TechnicalQuizzes />
          ) : active === 'Coding Practice' ? (
            <CodingPractice />
          ) : active === 'Mock Interviews' ? (
            <MockInterviews />
          ) : active === 'Find Jobs' ? (
            <FindJobs />
          ) : active === 'Learning Paths' ? (
            <LearningPaths />
          ) : (
            <section className="rounded-3xl border border-slate-200 bg-white p-8 md:p-12">
              <div className="mb-5 inline-flex rounded-2xl bg-indigo-50 p-4 text-indigo-600">
                <ActiveModuleIcon size={30} />
              </div>
              <p className="text-sm font-semibold text-indigo-600">CAREERTWIN AI WORKSPACE</p>
              <h2 className="mt-2 text-3xl font-bold text-slate-900">{active}</h2>
              <p className="mt-3 max-w-2xl leading-7 text-slate-500">
                This module is part of the NextGen AI Career Navigator. We will build its real functionality next, including assessments, saved progress and personalized recommendations.
              </p>
              <div className="mt-8 rounded-2xl bg-indigo-50 p-5">
                <p className="text-sm font-semibold text-indigo-900">Module selected successfully</p>
                <p className="mt-1 text-sm text-indigo-700">This is currently the interface foundation. No real assessment or AI analysis is running yet.</p>
              </div>
              <button onClick={() => navigateTo('Overview')} className="mt-7 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white hover:bg-indigo-700">Back to overview</button>
            </section>
          )}

          <footer className="border-t border-slate-200 py-5 text-center text-xs text-slate-400">
            NextGen AI Career Navigator · Your journey from learning to employment
          </footer>
        </div>
      </main>
    </div>
  )
}

export default App
