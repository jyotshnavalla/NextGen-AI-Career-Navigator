import { useCallback, useEffect, useMemo, useState } from 'react'
import {
  Bookmark,
  BookmarkCheck,
  BriefcaseBusiness,
  ExternalLink,
  Filter,
  MapPin,
  Search,
  Sparkles,
  TrendingUp,
} from 'lucide-react'
import { apiFetch } from '../lib/api'

type Job = {
  id: string
  title: string
  company: string
  location: string
  work_mode: string
  job_type: string
  experience: string
  salary: string
  source: string
  application_url: string
  description: string
  required_skills: string[]
  preferred_skills: string[]
  match_score?: number
  matching_skills?: string[]
  missing_skills?: string[]
  why_recommended?: string
  category?: string
  posted_at?: string
}

type ResumeProfile = {
  name?: string
  skills?: string[]
}

const API_BASE = 'http://127.0.0.1:8000/api/v1'

export default function FindJobs() {
  const [jobs, setJobs] = useState<Job[]>([])
  const [resumeProfile, setResumeProfile] = useState<ResumeProfile | null>(null)
  const [savedJobIds, setSavedJobIds] = useState<string[]>([])
  const [query, setQuery] = useState('')
  const [location, setLocation] = useState('All')
  const [workMode, setWorkMode] = useState('All')
  const [jobType, setJobType] = useState('All')
  const [selectedJob, setSelectedJob] = useState<Job | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const loadJobs = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const params = new URLSearchParams()
      if (query) params.set('q', query)
      if (location && location !== 'All') params.set('location', location)
      if (workMode && workMode !== 'All') params.set('work_mode', workMode)
      if (jobType && jobType !== 'All') params.set('job_type', jobType)
      params.set('minScore', '0')
      params.set('sort', 'best-match')

      const response = await apiFetch(`${API_BASE}/jobs?${params.toString()}`)
      if (!response.ok) {
        throw new Error('Unable to load jobs')
      }
      const data = await response.json()
      setJobs(data.jobs ?? [])
    } catch {
      setError('We could not load personalized opportunities right now.')
      setJobs([])
    } finally {
      setLoading(false)
    }
  }, [query, location, workMode, jobType])

  useEffect(() => {
    let active = true
    void apiFetch(`${API_BASE}/resume/profile`)
      .then(async (response) => {
        if (response.ok && active) setResumeProfile(await response.json() as ResumeProfile)
        else if (active) setResumeProfile(null)
      })
      .catch(() => {
        if (active) setResumeProfile(null)
      })
    void apiFetch(`${API_BASE}/saved-jobs`)
      .then(async (response) => {
        if (!response.ok || !active) return
        const data = await response.json()
        if (active) setSavedJobIds((data.jobs ?? []).map((job: Job) => job.id))
      })
      .catch(() => {
        if (active) setSavedJobIds([])
      })
    return () => { active = false }
  }, [])

  useEffect(() => {
    let active = true
    const timer = window.setTimeout(() => {
      if (active) void loadJobs()
    }, 0)
    return () => {
      active = false
      window.clearTimeout(timer)
    }
  }, [loadJobs])

  const groupedJobs = useMemo(() => {
    const sections = [
      { title: 'Best Matches for You', predicate: (job: Job) => (job.match_score ?? 0) >= 80 },
      { title: 'Jobs Matching Your Skills', predicate: (job: Job) => (job.matching_skills?.length ?? 0) >= 2 },
      { title: 'Entry-Level Opportunities', predicate: (job: Job) => /0-1|0-2|0-3/i.test(job.experience ?? '') },
      { title: 'Fresher Jobs', predicate: (job: Job) => /0-1|0-2/i.test(job.experience ?? '') },
      { title: 'Internship Opportunities', predicate: (job: Job) => /internship/i.test(job.job_type ?? '' ) },
      { title: 'Recently Added Opportunities', predicate: (job: Job) => !!job.posted_at && job.posted_at >= '2026-11-12' },
    ]

    return sections
      .map(section => ({ ...section, jobs: jobs.filter(section.predicate) }))
      .filter(section => section.jobs.length > 0)
  }, [jobs])

  const toggleSave = async (job: Job) => {
    const isSaved = savedJobIds.includes(job.id)
    try {
      const response = await apiFetch(`${API_BASE}/jobs/${job.id}/save`, {
        method: isSaved ? 'DELETE' : 'POST',
      })
      if (!response.ok) throw new Error('Save action failed')
      setSavedJobIds(current => isSaved ? current.filter(item => item !== job.id) : [...current, job.id])
    } catch {
      setError('Unable to update saved jobs right now.')
    }
  }

  const handleApply = async (job: Job) => {
    if (!job.application_url || !/^https?:\/\//i.test(job.application_url)) {
      setError('This role does not have a valid application URL.')
      return
    }

    window.open(job.application_url, '_blank', 'noopener,noreferrer')
    try {
      await apiFetch(`${API_BASE}/jobs/${job.id}/apply-click`, { method: 'POST' })
      await apiFetch(`${API_BASE}/applications?job_id=${encodeURIComponent(job.id)}&status=clicked`, { method: 'POST' })
    } catch {
      // ignore tracking errors for external navigation
    }
  }

  const topHeader = resumeProfile ? `${resumeProfile.name ?? 'Candidate'} • ${resumeProfile.skills?.slice(0, 4).join(', ') ?? 'Profile ready'}` : 'Upload your resume to discover jobs'

  return (
    <div className="space-y-6">
      <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <div className="mb-2 inline-flex items-center gap-2 rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
              <BriefcaseBusiness size={14} /> Personalized job discovery
            </div>
            <h2 className="text-2xl font-bold text-slate-900">Find Jobs</h2>
            <p className="mt-2 text-sm text-slate-500">{topHeader}</p>
          </div>
          <div className="flex items-center gap-2 rounded-2xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm text-slate-600">
            <TrendingUp size={16} className="text-indigo-600" />
            {resumeProfile ? 'Resume-driven recommendations enabled' : 'Resume not uploaded'}
          </div>
        </div>
      </div>

      {!resumeProfile ? (
        <div className="rounded-3xl border border-dashed border-indigo-200 bg-indigo-50/80 p-8 text-center">
          <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-indigo-600 text-white">
            <Sparkles size={24} />
          </div>
          <h3 className="text-xl font-bold text-slate-900">Upload your resume to discover jobs matched to your skills and experience.</h3>
          <p className="mt-2 text-sm text-slate-600">Your resume profile powers personalized matches, skills gaps, and relevant job recommendations.</p>
          <button
            onClick={() => window.dispatchEvent(new CustomEvent('career:go-dashboard-resume'))}
            className="mt-5 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white hover:bg-indigo-700"
          >
            Go to dashboard resume upload
          </button>
        </div>
      ) : (
        <>
          <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
            <div className="mb-4 flex items-center gap-2 text-sm font-semibold uppercase tracking-[0.12em] text-slate-500">
              <Filter size={15} /> Search and filter
            </div>
            <div className="grid gap-3 lg:grid-cols-[1.5fr_1fr_1fr_1fr]">
              <label className="relative block">
                <Search size={16} className="pointer-events-none absolute left-3 top-3.5 text-slate-400" />
                <input
                  value={query}
                  onChange={(event) => setQuery(event.target.value)}
                  placeholder="Search title, company, skills"
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 py-3 pl-10 pr-3 text-sm outline-none transition focus:border-indigo-400"
                />
              </label>

              <select value={location} onChange={(event) => setLocation(event.target.value)} className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-sm outline-none focus:border-indigo-400">
                <option value="All">All locations</option>
                <option value="Remote">Remote</option>
                <option value="Bengaluru">Bengaluru</option>
                <option value="Hyderabad">Hyderabad</option>
                <option value="Pune">Pune</option>
                <option value="Noida">Noida</option>
              </select>

              <select value={workMode} onChange={(event) => setWorkMode(event.target.value)} className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-sm outline-none focus:border-indigo-400">
                <option value="All">All modes</option>
                <option value="Remote">Remote</option>
                <option value="Hybrid">Hybrid</option>
                <option value="On-site">On-site</option>
              </select>

              <select value={jobType} onChange={(event) => setJobType(event.target.value)} className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-sm outline-none focus:border-indigo-400">
                <option value="All">All types</option>
                <option value="Full-time">Full-time</option>
                <option value="Internship">Internship</option>
              </select>
            </div>
          </div>

          {error && (
            <div className="rounded-2xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">{error}</div>
          )}

          {loading ? (
            <div className="rounded-3xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">Loading personalized opportunities...</div>
          ) : (
            <div className="space-y-8">
              {groupedJobs.length === 0 ? (
                <div className="rounded-3xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">
                  No jobs match your current filters. Try adjusting the search or location.
                </div>
              ) : (
                groupedJobs.map(section => (
                  <section key={section.title} className="space-y-4">
                    <div className="flex items-center justify-between">
                      <h3 className="text-xl font-bold text-slate-900">{section.title}</h3>
                      <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-600">{section.jobs.length}</span>
                    </div>

                    <div className="grid gap-4 xl:grid-cols-2">
                      {section.jobs.map(job => {
                        const isSaved = savedJobIds.includes(job.id)
                        const matchScore = Math.round(job.match_score ?? 0)

                        return (
                          <article key={job.id} className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
                            <div className="flex items-start justify-between gap-4">
                              <div>
                                <p className="text-xs font-semibold uppercase tracking-[0.1em] text-indigo-600">{job.source}</p>
                                <h4 className="mt-2 text-xl font-bold text-slate-900">{job.title}</h4>
                                <p className="mt-1 text-sm font-medium text-slate-600">{job.company}</p>
                              </div>
                              <div className="rounded-2xl bg-indigo-50 px-2.5 py-2 text-right text-sm font-bold text-indigo-700">
                                {matchScore}%
                              </div>
                            </div>

                            <div className="mt-4 flex flex-wrap gap-2 text-xs text-slate-600">
                              <span className="rounded-full bg-slate-100 px-2.5 py-1"><MapPin size={12} className="mr-1 inline" />{job.location}</span>
                              <span className="rounded-full bg-slate-100 px-2.5 py-1">{job.work_mode}</span>
                              <span className="rounded-full bg-slate-100 px-2.5 py-1">{job.job_type}</span>
                              <span className="rounded-full bg-slate-100 px-2.5 py-1">{job.experience}</span>
                            </div>

                            <p className="mt-4 text-sm leading-6 text-slate-600">{job.description}</p>

                            <div className="mt-4 flex flex-wrap gap-2 text-xs">
                              {(job.matching_skills ?? []).slice(0, 4).map(skill => (
                                <span key={skill} className="rounded-full bg-emerald-50 px-2.5 py-1 font-medium text-emerald-700">{skill}</span>
                              ))}
                            </div>

                            <div className="mt-4 rounded-2xl bg-slate-50 p-3 text-sm text-slate-600">
                              <div className="font-semibold text-slate-800">Why this matches</div>
                              <p className="mt-1">{job.why_recommended ?? 'Strong alignment with your career profile and skills.'}</p>
                            </div>

                            <div className="mt-4 flex flex-wrap items-center gap-2 text-xs text-slate-500">
                              <span>Salary: {job.salary}</span>
                              <span>•</span>
                              <span>Posted: {job.posted_at ?? 'recently'}</span>
                            </div>

                            <div className="mt-5 flex flex-wrap gap-2">
                              <button onClick={() => setSelectedJob(job)} className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50">
                                View details
                              </button>
                              <button onClick={() => handleApply(job)} className="rounded-xl bg-indigo-600 px-3 py-2 text-sm font-semibold text-white hover:bg-indigo-700">
                                Continue to official application
                              </button>
                              <button onClick={() => toggleSave(job)} className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50">
                                {isSaved ? <><BookmarkCheck size={14} className="mr-1 inline" />Saved</> : <><Bookmark size={14} className="mr-1 inline" />Save job</>}
                              </button>
                            </div>
                          </article>
                        )
                      })}
                    </div>
                  </section>
                ))
              )}
            </div>
          )}
        </>
      )}

      {selectedJob && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
          <div className="max-h-[90vh] w-full max-w-3xl overflow-y-auto rounded-3xl bg-white p-6 shadow-2xl">
            <div className="flex items-start justify-between gap-4">
              <div>
                <div className="text-xs font-semibold uppercase tracking-[0.12em] text-indigo-600">{selectedJob.source}</div>
                <h3 className="mt-2 text-2xl font-bold text-slate-900">{selectedJob.title}</h3>
                <p className="mt-1 text-sm text-slate-600">{selectedJob.company}</p>
              </div>
              <button onClick={() => setSelectedJob(null)} className="rounded-xl border border-slate-200 px-3 py-2 text-sm text-slate-600">Close</button>
            </div>

            <div className="mt-5 flex flex-wrap gap-2 text-xs text-slate-600">
              <span className="rounded-full bg-slate-100 px-2.5 py-1">{selectedJob.location}</span>
              <span className="rounded-full bg-slate-100 px-2.5 py-1">{selectedJob.work_mode}</span>
              <span className="rounded-full bg-slate-100 px-2.5 py-1">{selectedJob.job_type}</span>
              <span className="rounded-full bg-slate-100 px-2.5 py-1">{selectedJob.experience}</span>
            </div>

            <div className="mt-6 grid gap-4 md:grid-cols-2">
              <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
                <p className="text-sm font-semibold text-slate-800">Match score</p>
                <p className="mt-2 text-3xl font-bold text-indigo-700">{selectedJob.match_score ?? 0}%</p>
              </div>
              <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
                <p className="text-sm font-semibold text-slate-800">Salary</p>
                <p className="mt-2 text-lg font-bold text-slate-900">{selectedJob.salary}</p>
              </div>
            </div>

            <div className="mt-6 space-y-5">
              <div>
                <h4 className="text-base font-bold text-slate-900">Job description</h4>
                <p className="mt-2 text-sm leading-7 text-slate-600">{selectedJob.description}</p>
              </div>

              <div>
                <h4 className="text-base font-bold text-slate-900">Matching skills</h4>
                <div className="mt-2 flex flex-wrap gap-2">
                  {(selectedJob.matching_skills ?? []).map(skill => (
                    <span key={skill} className="rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-medium text-emerald-700">{skill}</span>
                  ))}
                </div>
              </div>

              <div>
                <h4 className="text-base font-bold text-slate-900">Missing skills</h4>
                <div className="mt-2 flex flex-wrap gap-2">
                  {(selectedJob.missing_skills ?? []).map(skill => (
                    <span key={skill} className="rounded-full bg-amber-50 px-2.5 py-1 text-xs font-medium text-amber-700">{skill}</span>
                  ))}
                </div>
              </div>

              <div>
                <h4 className="text-base font-bold text-slate-900">Why this role matches</h4>
                <p className="mt-2 text-sm leading-7 text-slate-600">{selectedJob.why_recommended ?? 'Strong role alignment with your profile and the current requirements.'}</p>
              </div>
            </div>

            <div className="mt-6 flex flex-wrap gap-3">
              <button onClick={() => handleApply(selectedJob)} className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-3 text-sm font-semibold text-white hover:bg-indigo-700">
                Continue to official application <ExternalLink size={15} />
              </button>
              <button onClick={() => toggleSave(selectedJob)} className="rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm font-semibold text-slate-700 hover:bg-slate-50">
                {savedJobIds.includes(selectedJob.id) ? 'Unsave job' : 'Save job'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
