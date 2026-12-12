import { useEffect, useMemo, useState, type ChangeEvent } from 'react'
import {
  CheckCircle2,
  FileText,
  RefreshCcw,
  Sparkles,
  Target,
  UploadCloud,
  XCircle,
} from 'lucide-react'
import { apiFetch } from '../lib/api'

const API_BASE = 'http://127.0.0.1:8000/api/v1'

type ResumeProfile = {
  name?: string
  email?: string | null
  phone?: string | null
  skills?: string[]
  education?: string[]
  projects?: string[]
  certifications?: string[]
  target_roles?: string[]
  summary?: string
  source_file?: string
  experience_years?: number
}

type AtsResult = {
  score: number
  components: {
    keyword_relevance: number
    resume_structure: number
    skill_match: number
    experience_relevance: number
    education_relevance: number
    project_relevance: number
  }
  matching_skills: string[]
  missing_skills: string[]
  matched_keywords: string[]
  missing_keywords: string[]
  suggestions: string[]
  method: string
}

export default function ResumeAnalyzer() {
  const [profile, setProfile] = useState<ResumeProfile | null>(null)
  const [uploading, setUploading] = useState(false)
  const [analyzing, setAnalyzing] = useState(false)
  const [jobDescription, setJobDescription] = useState('')
  const [atsResult, setAtsResult] = useState<AtsResult | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    void apiFetch(`${API_BASE}/resume/profile`)
      .then(async (response) => {
        if (!active) return
        if (!response.ok) {
          setProfile(null)
          return
        }
        setProfile(await response.json() as ResumeProfile)
      })
      .catch(() => {
        if (active) setError('Could not load your saved resume profile.')
      })
    return () => { active = false }
  }, [])

  const handleUpload = async (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (!file) return

    const formData = new FormData()
    formData.append('file', file)
    setUploading(true)
    setError('')

    try {
      const response = await apiFetch(`${API_BASE}/resume/upload`, {
        method: 'POST',
        body: formData,
      })
      if (!response.ok) {
        throw new Error('Resume upload failed.')
      }
      const result = await response.json()
      setProfile(result.profile)
      setError('')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to upload resume.')
    } finally {
      setUploading(false)
      event.target.value = ''
    }
  }

  const handleAnalyze = async () => {
    if (!jobDescription.trim()) {
      setError('Paste a job description to run ATS analysis.')
      return
    }

    setAnalyzing(true)
    setError('')

    try {
      const response = await apiFetch(`${API_BASE}/ats/score`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ job_description: jobDescription, include_model_prediction: false }),
      })
      if (!response.ok) {
        throw new Error('ATS analysis failed.')
      }
      const data: AtsResult = await response.json()
      setAtsResult(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to calculate ATS score.')
    } finally {
      setAnalyzing(false)
    }
  }

  const scoreCards = useMemo(
    () => [
      { label: 'Keyword Relevance', value: atsResult?.components.keyword_relevance ?? 0 },
      { label: 'Resume Structure', value: atsResult?.components.resume_structure ?? 0 },
      { label: 'Skill Match', value: atsResult?.components.skill_match ?? 0 },
      { label: 'Experience', value: atsResult?.components.experience_relevance ?? 0 },
    ],
    [atsResult],
  )

  return (
    <div className="space-y-6">
      <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="mb-3 inline-flex items-center gap-2 rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
          <FileText size={14} /> Resume Analyzer
        </div>
        <h2 className="text-2xl font-bold text-slate-900">Resume quality and ATS fit</h2>
        <p className="mt-2 text-sm text-slate-500">
          Upload a resume, extract skills, and compare it with a target job description using the backend ATS scoring service.
        </p>
      </section>

      <div className="grid gap-6 xl:grid-cols-[1.1fr_1.3fr]">
        <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
          <div className="flex items-center justify-between gap-3">
            <div>
              <h3 className="text-lg font-bold text-slate-900">Resume profile</h3>
              <p className="mt-1 text-sm text-slate-500">Your parsed profile is saved and reused across NextGen Career modules.</p>
            </div>
            <label className="inline-flex cursor-pointer items-center gap-2 rounded-xl bg-indigo-600 px-4 py-3 text-sm font-semibold text-white hover:bg-indigo-700">
              <UploadCloud size={16} />
              {uploading ? 'Uploading...' : 'Upload resume'}
              <input type="file" accept=".pdf,.docx,.txt" className="hidden" onChange={handleUpload} />
            </label>
          </div>

          {profile ? (
            <div className="mt-6 space-y-4">
              <div className="rounded-2xl bg-slate-50 p-4">
                <p className="text-xs font-semibold uppercase tracking-[0.12em] text-slate-400">Detected candidate</p>
                <h4 className="mt-2 text-xl font-bold text-slate-900">{profile.name || 'Career Candidate'}</h4>
                <p className="mt-1 text-sm text-slate-600">{[profile.email, profile.phone].filter(Boolean).join(' • ') || 'No contact details found'}</p>
              </div>

              <div className="grid gap-3 sm:grid-cols-2">
                <div className="rounded-2xl border border-slate-200 p-4">
                  <p className="text-xs font-semibold uppercase tracking-[0.12em] text-slate-400">Experience</p>
                  <p className="mt-2 text-lg font-bold text-slate-900">{profile.experience_years ?? 0} years</p>
                </div>
                <div className="rounded-2xl border border-slate-200 p-4">
                  <p className="text-xs font-semibold uppercase tracking-[0.12em] text-slate-400">Source file</p>
                  <p className="mt-2 text-sm font-semibold text-slate-800">{profile.source_file || 'Not saved yet'}</p>
                </div>
              </div>

              <div>
                <p className="text-xs font-semibold uppercase tracking-[0.12em] text-slate-400">Skills</p>
                <div className="mt-2 flex flex-wrap gap-2">
                  {(profile.skills ?? []).length > 0 ? (
                    (profile.skills ?? []).map((skill) => (
                      <span key={skill} className="rounded-full bg-indigo-50 px-2.5 py-1 text-xs font-medium text-indigo-700">{skill}</span>
                    ))
                  ) : (
                    <span className="text-sm text-slate-500">No skills detected yet.</span>
                  )}
                </div>
              </div>

              <div>
                <p className="text-xs font-semibold uppercase tracking-[0.12em] text-slate-400">Education</p>
                <p className="mt-2 text-sm text-slate-700">{(profile.education ?? []).join(', ') || 'No education details detected.'}</p>
              </div>

              <div>
                <p className="text-xs font-semibold uppercase tracking-[0.12em] text-slate-400">Target roles</p>
                <p className="mt-2 text-sm text-slate-700">{(profile.target_roles ?? []).join(', ') || 'No target roles identified.'}</p>
              </div>
            </div>
          ) : (
            <div className="mt-6 rounded-2xl border border-dashed border-indigo-200 bg-indigo-50 p-6 text-center">
              <Sparkles className="mx-auto text-indigo-600" size={28} />
              <p className="mt-4 text-base font-semibold text-slate-800">No resume uploaded yet</p>
              <p className="mt-2 text-sm text-slate-600">Upload a PDF, DOCX, or TXT file to parse your details and run ATS scoring.</p>
            </div>
          )}
        </div>

        <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
          <div className="flex items-center justify-between gap-2">
            <h3 className="text-lg font-bold text-slate-900">ATS comparison</h3>
            <button
              onClick={() => setJobDescription('')}
              className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
            >
              <RefreshCcw size={14} /> Clear
            </button>
          </div>

          <textarea
            value={jobDescription}
            onChange={(event) => setJobDescription(event.target.value)}
            placeholder="Paste a job description here..."
            className="mt-4 h-56 w-full resize-none rounded-2xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-700 outline-none focus:border-indigo-400"
          />

          <button
            onClick={() => void handleAnalyze()}
            disabled={analyzing || !jobDescription.trim()}
            className="mt-4 inline-flex w-full items-center justify-center rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60"
          >
            {analyzing ? 'Analyzing...' : 'Run ATS match'}
          </button>

          {error && (
            <div className="mt-4 rounded-2xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">{error}</div>
          )}

          {atsResult && (
            <div className="mt-6 space-y-5">
              <div className="rounded-2xl bg-gradient-to-r from-indigo-700 to-violet-600 p-5 text-white">
                <p className="text-xs uppercase tracking-[0.12em] text-indigo-100">ATS score</p>
                <p className="mt-3 text-5xl font-bold">{atsResult.score}%</p>
                <p className="mt-2 text-sm text-indigo-100">{atsResult.method}</p>
              </div>

              <div className="grid gap-3 sm:grid-cols-2">
                {scoreCards.map((card) => (
                  <div key={card.label} className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
                    <p className="text-xs font-semibold uppercase tracking-[0.12em] text-slate-400">{card.label}</p>
                    <p className="mt-2 text-xl font-bold text-slate-900">{card.value}%</p>
                  </div>
                ))}
              </div>

              <div className="rounded-2xl border border-slate-200 p-4">
                <div className="mb-2 flex items-center gap-2 text-sm font-semibold text-slate-800"><Target size={16} /> Matching skills</div>
                <div className="flex flex-wrap gap-2">
                  {atsResult.matching_skills.length ? (
                    atsResult.matching_skills.map((skill) => (
                      <span key={skill} className="rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-medium text-emerald-700">{skill}</span>
                    ))
                  ) : (
                    <span className="text-sm text-slate-500">No strong skill overlap detected.</span>
                  )}
                </div>
              </div>

              <div className="rounded-2xl border border-slate-200 p-4">
                <div className="mb-2 flex items-center gap-2 text-sm font-semibold text-slate-800"><XCircle size={16} className="text-amber-600" /> Missing skills</div>
                <div className="flex flex-wrap gap-2">
                  {atsResult.missing_skills.length ? (
                    atsResult.missing_skills.map((skill) => (
                      <span key={skill} className="rounded-full bg-amber-50 px-2.5 py-1 text-xs font-medium text-amber-700">{skill}</span>
                    ))
                  ) : (
                    <span className="text-sm text-slate-500">No missing keywords found.</span>
                  )}
                </div>
              </div>

              <div className="rounded-2xl border border-slate-200 p-4">
                <div className="mb-2 flex items-center gap-2 text-sm font-semibold text-slate-800"><CheckCircle2 size={16} className="text-emerald-600" /> Improvement suggestions</div>
                <ul className="space-y-2 text-sm text-slate-600">
                  {atsResult.suggestions.map((suggestion) => (
                    <li key={suggestion} className="list-disc pl-5">{suggestion}</li>
                  ))}
                </ul>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
