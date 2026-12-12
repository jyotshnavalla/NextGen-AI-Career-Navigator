import { useEffect, useMemo, useState } from 'react'
import {
  BookOpen,
  CheckCircle2,
  Clock3,
  ExternalLink,
  GraduationCap,
  Play,
  RotateCcw,
  Search,
  Sparkles,
  Target,
} from 'lucide-react'
import { apiFetch } from '../lib/api'

const API_URL = 'http://127.0.0.1:8000/api/v1/learning-paths'

type CourseProgress = {
  status: 'not_started' | 'in_progress' | 'completed'
  updated_at: string | null
}

type Course = {
  id: string
  title: string
  provider: string
  description: string
  skills: string[]
  duration: string
  level: string
  url: string
  progress: CourseProgress
}

type LearningPath = {
  id: string
  title: string
  description: string
  role: string
  skills: string[]
  level: string
  match_score: number
  matched_skills: string[]
  missing_skills: string[]
  recommendation_reason: string
  completed_courses: number
  total_courses: number
  progress_percent: number
  courses: Course[]
}

type LearningPathsResponse = {
  learning_paths: LearningPath[]
  has_resume_profile: boolean
}

async function fetchLearningPaths(): Promise<LearningPathsResponse> {
  const response = await apiFetch(API_URL)
  if (!response.ok) {
    throw new Error('Unable to load learning paths.')
  }
  return response.json()
}

export default function LearningPaths() {
  const [learningPaths, setLearningPaths] = useState<LearningPath[]>([])
  const [hasResumeProfile, setHasResumeProfile] = useState(false)
  const [query, setQuery] = useState('')
  const [selectedPath, setSelectedPath] = useState('all')
  const [selectedGapPathId, setSelectedGapPathId] = useState('')
  const [loading, setLoading] = useState(true)
  const [updatingCourseId, setUpdatingCourseId] = useState<string | null>(null)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const loadLearningPaths = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await fetchLearningPaths()
      setLearningPaths(data.learning_paths)
      setHasResumeProfile(data.has_resume_profile)
    } catch {
      setError('We could not load learning paths. Check that the backend is running and try again.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    let active = true
    fetchLearningPaths()
      .then((data) => {
        if (!active) return
        setLearningPaths(data.learning_paths)
        setHasResumeProfile(data.has_resume_profile)
        setLoading(false)
      })
      .catch(() => {
        if (!active) return
        setError('We could not load learning paths. Check that the backend is running and try again.')
        setLoading(false)
      })
    return () => {
      active = false
    }
  }, [])

  const filteredPaths = useMemo(() => {
    const normalizedQuery = query.trim().toLowerCase()
    return learningPaths.filter((path) => {
      if (selectedPath !== 'all' && path.id !== selectedPath) return false
      if (!normalizedQuery) return true

      const searchableText = [
        path.title,
        path.description,
        path.role,
        ...path.skills,
        ...path.courses.flatMap((course) => [
          course.title,
          course.provider,
          ...course.skills,
        ]),
      ].join(' ').toLowerCase()

      return searchableText.includes(normalizedQuery)
    })
  }, [learningPaths, query, selectedPath])

  const updateProgress = async (course: Course, status: 'in_progress' | 'completed') => {
    setUpdatingCourseId(course.id)
    setError('')
    setNotice('')
    try {
      const response = await apiFetch(`${API_URL}/progress/${course.id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status }),
      })
      if (!response.ok) {
        throw new Error('Unable to save course progress.')
      }
      await loadLearningPaths()
      setNotice(status === 'completed' ? 'Course marked as complete.' : 'Course added to your learning progress.')
    } catch {
      setError('We could not save your progress. Please try again.')
    } finally {
      setUpdatingCourseId(null)
    }
  }

  const resetProgress = async (course: Course) => {
    setUpdatingCourseId(course.id)
    setError('')
    setNotice('')
    try {
      const response = await apiFetch(`${API_URL}/progress/${course.id}`, { method: 'DELETE' })
      if (!response.ok) {
        throw new Error('Unable to reset course progress.')
      }
      await loadLearningPaths()
      setNotice('Course progress reset.')
    } catch {
      setError('We could not reset your progress. Please try again.')
    } finally {
      setUpdatingCourseId(null)
    }
  }

  const openCourse = async (course: Course) => {
    window.open(course.url, '_blank', 'noopener,noreferrer')
    if (course.progress.status === 'not_started') {
      await updateProgress(course, 'in_progress')
    }
  }

  const totalCourses = learningPaths.reduce((sum, path) => sum + path.total_courses, 0)
  const completedCourses = learningPaths.reduce((sum, path) => sum + path.completed_courses, 0)
  const inProgressCourses = learningPaths.reduce(
    (sum, path) => sum + path.courses.filter((course) => course.progress.status === 'in_progress').length,
    0,
  )
  const analysisPath = learningPaths.find((path) => path.id === selectedGapPathId) ?? learningPaths[0]
  const gapSkills = new Set((analysisPath?.missing_skills ?? []).map((skill) => skill.toLowerCase()))
  const recommendedGapCourses = analysisPath?.courses
    .filter((course) => course.skills.some((skill) => gapSkills.has(skill.toLowerCase())))
    .slice(0, 3) ?? []
  const skillCoverage = analysisPath?.skills.length
    ? Math.round((analysisPath.matched_skills.length / analysisPath.skills.length) * 100)
    : 0

  return (
    <div className="space-y-7">
      <section className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-indigo-700 via-indigo-600 to-violet-600 p-7 text-white md:p-9">
        <div className="relative z-10 max-w-3xl">
          <div className="mb-4 inline-flex items-center gap-2 rounded-full bg-white/15 px-3 py-1.5 text-xs font-medium">
            <GraduationCap size={15} /> NextGen Career Workspace
          </div>
          <h1 className="text-3xl font-bold md:text-4xl">Learning Paths</h1>
          <p className="mt-3 max-w-2xl text-sm leading-6 text-indigo-100">
            Follow a practical sequence of curated courses, build job-ready skills, and keep track of your progress.
          </p>
        </div>
        <div className="absolute -right-12 -top-20 h-72 w-72 rounded-full border-[38px] border-white/10" />
      </section>

      {error && (
        <div role="alert" className="flex items-center justify-between gap-4 rounded-2xl border border-red-200 bg-red-50 px-5 py-4 text-sm text-red-700">
          <span>{error}</span>
          <button onClick={() => void loadLearningPaths()} className="font-semibold underline">Retry</button>
        </div>
      )}
      {notice && <p role="status" className="rounded-2xl border border-emerald-200 bg-emerald-50 px-5 py-4 text-sm text-emerald-800">{notice}</p>}

      {!hasResumeProfile && !loading && (
        <div className="flex flex-col gap-3 rounded-2xl border border-indigo-100 bg-indigo-50 p-5 sm:flex-row sm:items-center">
          <Sparkles className="shrink-0 text-indigo-600" size={21} />
          <p className="text-sm leading-6 text-indigo-900">
            Upload a resume from the dashboard to rank paths using your extracted skills. You can still explore and track every course without one.
          </p>
        </div>
      )}

      {analysisPath && (
        <section aria-labelledby="skill-gap-heading" className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm md:p-7">
          <div className="flex flex-col justify-between gap-4 md:flex-row md:items-start">
            <div>
              <div className="mb-2 inline-flex items-center gap-2 rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
                <Target size={14} /> Personalized career fit
              </div>
              <h2 id="skill-gap-heading" className="text-2xl font-bold text-slate-900">Skill gap analysis</h2>
              <p className="mt-1 max-w-2xl text-sm leading-6 text-slate-500">
                Compare skills extracted from your resume with the requirements for a target role.
              </p>
            </div>
            <label className="block text-sm font-medium text-slate-700">
              Target role
              <select
                aria-label="Skill gap target role"
                value={analysisPath.id}
                onChange={(event) => setSelectedGapPathId(event.target.value)}
                className="mt-2 block w-full min-w-56 rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm outline-none focus:border-indigo-400"
              >
                {learningPaths.map((path) => (
                  <option key={path.id} value={path.id}>{path.role}</option>
                ))}
              </select>
            </label>
          </div>

          <div className="mt-6 grid gap-5 lg:grid-cols-[0.8fr_1.2fr]">
            <div className="rounded-2xl bg-slate-50 p-5">
              <div className="flex items-end justify-between gap-3">
                <div>
                  <p className="text-sm font-semibold text-slate-700">{analysisPath.role} skill coverage</p>
                  <p className="mt-1 text-xs text-slate-500">
                    {analysisPath.matched_skills.length} of {analysisPath.skills.length} required skills found
                  </p>
                </div>
                <span className="text-3xl font-bold text-indigo-700">{skillCoverage}%</span>
              </div>
              <div
                role="progressbar"
                aria-label="Required skill coverage"
                aria-valuemin={0}
                aria-valuemax={100}
                aria-valuenow={skillCoverage}
                className="mt-4 h-2.5 overflow-hidden rounded-full bg-slate-200"
              >
                <div className="h-full rounded-full bg-indigo-600 transition-all" style={{ width: `${skillCoverage}%` }} />
              </div>
              <p className="mt-3 text-xs leading-5 text-slate-500">
                {hasResumeProfile
                  ? analysisPath.missing_skills.length
                    ? `${analysisPath.missing_skills.length} skill${analysisPath.missing_skills.length === 1 ? '' : 's'} to develop for this role.`
                    : 'All listed role skills were found in your extracted resume profile.'
                  : 'Upload your resume to calculate coverage from your own extracted skills.'}
              </p>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div className="rounded-2xl border border-emerald-100 bg-emerald-50/60 p-4">
                <p className="text-sm font-semibold text-emerald-800">Skills found</p>
                <div className="mt-3 flex flex-wrap gap-2">
                  {analysisPath.matched_skills.length ? analysisPath.matched_skills.map((skill) => (
                    <span key={skill} className="rounded-full bg-white px-2.5 py-1 text-xs font-medium text-emerald-700">{skill}</span>
                  )) : <span className="text-sm text-slate-500">No matching skills detected yet.</span>}
                </div>
              </div>
              <div className="rounded-2xl border border-amber-100 bg-amber-50/60 p-4">
                <p className="text-sm font-semibold text-amber-800">Skills to build</p>
                <div className="mt-3 flex flex-wrap gap-2">
                  {analysisPath.missing_skills.length ? analysisPath.missing_skills.map((skill) => (
                    <span key={skill} className="rounded-full bg-white px-2.5 py-1 text-xs font-medium text-amber-800">{skill}</span>
                  )) : <span className="text-sm text-slate-500">No gaps in this role’s listed skills.</span>}
                </div>
              </div>
            </div>
          </div>

          {recommendedGapCourses.length > 0 && (
            <div className="mt-5 border-t border-slate-100 pt-5">
              <p className="text-sm font-semibold text-slate-800">Recommended learning for these gaps</p>
              <div className="mt-3 grid gap-3 md:grid-cols-3">
                {recommendedGapCourses.map((course) => (
                  <div key={course.id} className="rounded-2xl border border-slate-200 p-4">
                    <p className="font-semibold text-slate-800">{course.title}</p>
                    <p className="mt-1 text-xs text-slate-500">{course.provider}</p>
                    <p className="mt-2 text-xs text-indigo-700">
                      Covers {course.skills.filter((skill) => gapSkills.has(skill.toLowerCase())).join(', ')}
                    </p>
                    <button
                      onClick={() => void openCourse(course)}
                      className="mt-4 inline-flex items-center gap-2 text-xs font-semibold text-indigo-700 hover:text-indigo-900"
                    >
                      Open course <ExternalLink size={13} />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}
        </section>
      )}

      <section className="grid gap-4 sm:grid-cols-3">
        {[
          { label: 'Available courses', value: totalCourses, icon: BookOpen, color: 'bg-indigo-50 text-indigo-700' },
          { label: 'In progress', value: inProgressCourses, icon: Target, color: 'bg-amber-50 text-amber-700' },
          { label: 'Completed', value: completedCourses, icon: CheckCircle2, color: 'bg-emerald-50 text-emerald-700' },
        ].map((stat) => {
          const Icon = stat.icon
          return (
            <div key={stat.label} className="rounded-2xl border border-slate-200 bg-white p-5">
              <span className={`inline-flex rounded-xl p-2.5 ${stat.color}`}><Icon size={20} /></span>
              <p className="mt-4 text-sm text-slate-500">{stat.label}</p>
              <p className="mt-1 text-2xl font-bold text-slate-900">{loading ? '—' : stat.value}</p>
            </div>
          )
        })}
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm md:p-5">
        <div className="grid gap-3 lg:grid-cols-[minmax(240px,1fr)_auto] lg:items-center">
          <label className="relative block">
            <Search size={17} className="pointer-events-none absolute left-3 top-3.5 text-slate-400" />
            <input
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Search paths, courses, providers, or skills"
              className="w-full rounded-xl border border-slate-200 bg-slate-50 py-3 pl-10 pr-3 text-sm outline-none focus:border-indigo-400"
            />
          </label>
          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => setSelectedPath('all')}
              className={`rounded-xl px-4 py-2.5 text-sm font-medium ${selectedPath === 'all' ? 'bg-indigo-600 text-white' : 'bg-slate-100 text-slate-600 hover:bg-slate-200'}`}
            >
              All paths
            </button>
            {learningPaths.map((path) => (
              <button
                key={path.id}
                onClick={() => setSelectedPath(path.id)}
                className={`rounded-xl px-4 py-2.5 text-sm font-medium ${selectedPath === path.id ? 'bg-indigo-600 text-white' : 'bg-slate-100 text-slate-600 hover:bg-slate-200'}`}
              >
                {path.title}
              </button>
            ))}
          </div>
        </div>
      </section>

      {loading ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-10 text-center text-sm text-slate-500">
          Loading your learning paths...
        </div>
      ) : filteredPaths.length === 0 ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-10 text-center">
          <BookOpen className="mx-auto mb-3 text-slate-400" size={30} />
          <p className="font-semibold text-slate-800">No paths match that search.</p>
          <p className="mt-1 text-sm text-slate-500">Try another course, provider, or skill.</p>
        </div>
      ) : (
        <div className="space-y-6">
          {filteredPaths.map((path) => (
            <section key={path.id} className="overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-sm">
              <div className="border-b border-slate-100 p-6 md:p-7">
                <div className="flex flex-col justify-between gap-5 lg:flex-row lg:items-start">
                  <div className="max-w-3xl">
                    <div className="mb-3 flex flex-wrap items-center gap-2">
                      <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">{path.role}</span>
                      <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-600">{path.level}</span>
                      {hasResumeProfile && (
                        <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700">
                          <Sparkles size={12} /> {path.match_score}% skill fit
                        </span>
                      )}
                    </div>
                    <h2 className="text-2xl font-bold text-slate-900">{path.title}</h2>
                    <p className="mt-2 text-sm leading-6 text-slate-600">{path.description}</p>
                    {hasResumeProfile && (
                      <p className="mt-3 text-sm text-indigo-700">{path.recommendation_reason}</p>
                    )}
                    <div className="mt-4 flex flex-wrap gap-2">
                      {path.skills.map((skill) => (
                        <span
                          key={skill}
                          className={`rounded-full px-2.5 py-1 text-xs font-medium ${path.matched_skills.includes(skill) ? 'bg-emerald-50 text-emerald-700' : 'bg-slate-100 text-slate-600'}`}
                        >
                          {skill}
                        </span>
                      ))}
                    </div>
                  </div>
                  <div className="w-full rounded-2xl bg-slate-50 p-4 lg:max-w-64">
                    <div className="flex items-center justify-between gap-3 text-sm">
                      <span className="font-semibold text-slate-700">Path progress</span>
                      <span className="font-bold text-indigo-700">{path.progress_percent}%</span>
                    </div>
                    <div className="mt-3 h-2 overflow-hidden rounded-full bg-slate-200">
                      <div className="h-full rounded-full bg-indigo-600 transition-all" style={{ width: `${path.progress_percent}%` }} />
                    </div>
                    <p className="mt-2 text-xs text-slate-500">{path.completed_courses} of {path.total_courses} courses completed</p>
                  </div>
                </div>
              </div>

              <div className="space-y-3 p-4 md:p-6">
                {path.courses.map((course, index) => {
                  const isUpdating = updatingCourseId === course.id
                  const isCompleted = course.progress.status === 'completed'
                  const isInProgress = course.progress.status === 'in_progress'

                  return (
                    <article key={course.id} className="rounded-2xl border border-slate-200 p-4 transition hover:border-indigo-200 md:p-5">
                      <div className="flex flex-col gap-4 md:flex-row md:items-start">
                        <div className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-xl ${isCompleted ? 'bg-emerald-50 text-emerald-600' : 'bg-indigo-50 text-indigo-600'}`}>
                          {isCompleted ? <CheckCircle2 size={22} /> : <span className="font-bold">{String(index + 1).padStart(2, '0')}</span>}
                        </div>
                        <div className="min-w-0 flex-1">
                          <div className="flex flex-wrap items-center gap-2">
                            <h3 className="font-bold text-slate-900">{course.title}</h3>
                            {isInProgress && <span className="rounded-full bg-amber-50 px-2.5 py-1 text-xs font-semibold text-amber-700">In progress</span>}
                            {isCompleted && <span className="rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-semibold text-emerald-700">Completed</span>}
                          </div>
                          <p className="mt-1 text-sm font-medium text-indigo-700">{course.provider}</p>
                          <p className="mt-2 text-sm leading-6 text-slate-600">{course.description}</p>
                          <div className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-2 text-xs text-slate-500">
                            <span className="inline-flex items-center gap-1"><Clock3 size={14} /> {course.duration}</span>
                            <span>{course.level}</span>
                            {course.skills.map((skill) => (
                              <span key={skill} className="rounded-full bg-slate-100 px-2.5 py-1">{skill}</span>
                            ))}
                          </div>
                        </div>
                        <div className="flex shrink-0 flex-wrap gap-2 md:justify-end">
                          <button
                            onClick={() => void openCourse(course)}
                            disabled={isUpdating}
                            className="inline-flex items-center justify-center gap-2 rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
                          >
                            {isInProgress || isCompleted ? <ExternalLink size={16} /> : <Play size={16} />}
                            {isInProgress || isCompleted ? 'Open course' : 'Start course'}
                          </button>
                          {isCompleted ? (
                            <button
                              onClick={() => void resetProgress(course)}
                              disabled={isUpdating}
                              aria-label={`Reset ${course.title} progress`}
                              title="Reset progress"
                              className="inline-flex items-center justify-center rounded-xl border border-slate-200 p-2.5 text-slate-500 hover:bg-slate-50 disabled:opacity-50"
                            >
                              <RotateCcw size={17} />
                            </button>
                          ) : (
                            <button
                              onClick={() => void updateProgress(course, 'completed')}
                              disabled={isUpdating}
                              className="rounded-xl border border-slate-200 px-4 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-50"
                            >
                              {isUpdating ? 'Saving...' : 'Mark complete'}
                            </button>
                          )}
                        </div>
                      </div>
                    </article>
                  )
                })}
              </div>
            </section>
          ))}
        </div>
      )}
    </div>
  )
}
