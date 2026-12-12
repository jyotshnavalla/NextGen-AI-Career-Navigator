import { useMemo, useState } from 'react'
import {
  BrainCircuit,
  BookOpen,
  CheckCircle2,
  Clock3,
  RefreshCcw,
  Trophy,
  XCircle,
} from 'lucide-react'
import { apiFetch } from '../lib/api'

const API_URL = 'http://127.0.0.1:8000/api/v1/technical'

type Question = {
  id: number
  category: string
  difficulty: string
  question: string
  options: string[]
}

type Result = {
  score: number
  total_questions: number
  percentage: number
  results: Array<{
    question_id: number
    your_answer: string
    correct_answer: string
    is_correct: boolean
    explanation: string
  }>
}

const categories = [
  'Python',
  'Java',
  'C',
  'C++',
  'SQL',
  'DBMS',
  'OOP',
  'DSA',
  'Operating Systems',
  'Computer Networks',
  'Software Engineering',
  'Cloud Computing',
  'Machine Learning',
]

export default function TechnicalQuizzes() {
  const [category, setCategory] = useState(categories[0])
  const [difficulty, setDifficulty] = useState('All')
  const [questions, setQuestions] = useState<Question[]>([])
  const [answers, setAnswers] = useState<Record<number, string>>({})
  const [result, setResult] = useState<Result | null>(null)
  const [started, setStarted] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [timeLeft, setTimeLeft] = useState(10 * 60)

  const answeredCount = useMemo(() => Object.keys(answers).length, [answers])

  const formatTime = (seconds: number) => {
    const minutes = Math.floor(seconds / 60)
    const remainingSeconds = seconds % 60
    return `${String(minutes).padStart(2, '0')}:${String(remainingSeconds).padStart(2, '0')}`
  }

  const resetQuiz = () => {
    setStarted(false)
    setQuestions([])
    setAnswers({})
    setResult(null)
    setError('')
    setTimeLeft(10 * 60)
  }

  const startQuiz = async () => {
    setLoading(true)
    setError('')
    setResult(null)
    setTimeLeft(10 * 60)

    try {
      const params = new URLSearchParams({ category })
      if (difficulty !== 'All') params.set('difficulty', difficulty)
      const response = await apiFetch(`${API_URL}/questions?${params.toString()}`)
      if (!response.ok) {
        throw new Error('Unable to load questions from backend.')
      }
      const data = await response.json()
      if (!data.questions || data.questions.length === 0) {
        throw new Error('No questions available for this category.')
      }
      setQuestions(data.questions)
      setStarted(true)
      setAnswers({})
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not load technical quiz questions.')
    } finally {
      setLoading(false)
    }
  }

  const submitQuiz = async () => {
    if (!questions.length) return
    setLoading(true)
    setError('')

    try {
      const response = await apiFetch(`${API_URL}/submit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          category,
          difficulty,
          duration_seconds: 10 * 60 - timeLeft,
          answers: Object.fromEntries(questions.map((question) => [String(question.id), answers[question.id] ?? ''])),
        }),
      })
      if (!response.ok) {
        throw new Error('Technical quiz submission failed.')
      }
      const data: Result = await response.json()
      setResult(data)
      setStarted(false)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to submit quiz.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="mb-3 inline-flex items-center gap-2 rounded-full bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-700">
          <BrainCircuit size={14} /> Technical assessment centre
        </div>
        <h2 className="text-2xl font-bold text-slate-900">Technical Quizzes</h2>
        <p className="mt-2 text-sm text-slate-500">
          Practice core CS topics with randomized questions, score tracking, and explanations from the backend question bank.
        </p>
      </section>

      {!started && !result && (
        <div className="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">
          <div className="mb-6 flex items-center gap-3">
            <div className="rounded-2xl bg-blue-100 p-3 text-blue-700">
              <BookOpen size={28} />
            </div>
            <div>
              <h3 className="text-xl font-bold text-slate-900">Start a technical quiz</h3>
              <p className="text-sm text-slate-500">Choose the category and difficulty you want to practice.</p>
            </div>
          </div>

          <div className="grid gap-5 md:grid-cols-2">
            <div>
              <label className="mb-2 block text-sm font-semibold text-slate-700">Technology</label>
              <select
                value={category}
                onChange={(event) => setCategory(event.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-sm outline-none focus:border-blue-500"
              >
                {categories.map((item) => (
                  <option key={item} value={item}>{item}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="mb-2 block text-sm font-semibold text-slate-700">Difficulty</label>
              <select
                value={difficulty}
                onChange={(event) => setDifficulty(event.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-sm outline-none focus:border-blue-500"
              >
                <option value="All">All</option>
                <option value="Easy">Easy</option>
                <option value="Medium">Medium</option>
              </select>
            </div>
          </div>

          <div className="mt-6 grid gap-4 sm:grid-cols-2">
            <div className="rounded-2xl bg-blue-50 p-4">
              <Clock3 className="mb-2 text-blue-700" size={20} />
              <p className="font-semibold text-slate-800">10 minutes</p>
              <p className="text-xs text-slate-500">Timer is enabled for each attempt.</p>
            </div>
            <div className="rounded-2xl bg-blue-50 p-4">
              <Trophy className="mb-2 text-blue-700" size={20} />
              <p className="font-semibold text-slate-800">Auto-scored</p>
              <p className="text-xs text-slate-500">Correct answers and explanations are returned after submission.</p>
            </div>
          </div>

          {error && <p className="mt-5 text-sm text-red-600">{error}</p>}

          <button
            onClick={() => void startQuiz()}
            disabled={loading}
            className="mt-6 inline-flex w-full items-center justify-center rounded-xl bg-blue-600 px-5 py-3 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-60"
          >
            {loading ? 'Loading questions...' : 'Start quiz'}
          </button>
        </div>
      )}

      {started && !result && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <p className="text-sm text-slate-500">{category}</p>
                <p className="font-bold text-slate-900">{difficulty === 'All' ? 'Mixed difficulty' : `${difficulty} level`}</p>
              </div>
              <div className="flex items-center gap-2 font-bold text-blue-700">
                <Clock3 size={18} />
                {formatTime(timeLeft)}
              </div>
              <div className="text-sm font-semibold text-slate-600">{answeredCount}/{questions.length} answered</div>
            </div>
          </div>

          {questions.map((question, index) => (
            <div key={question.id} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <p className="mb-3 text-sm font-semibold uppercase tracking-[0.12em] text-blue-600">Question {index + 1} · {question.difficulty}</p>
              <h3 className="mb-5 text-lg font-semibold text-slate-900">{question.question}</h3>
              <div className="grid gap-3 sm:grid-cols-2">
                {question.options.map((option) => {
                  const selected = answers[question.id] === option
                  return (
                    <button
                      key={option}
                      onClick={() => setAnswers((prev) => ({ ...prev, [question.id]: option }))}
                      className={`rounded-xl border p-4 text-left transition ${
                        selected ? 'border-blue-600 bg-blue-50 text-blue-700' : 'border-slate-200 hover:border-blue-300'
                      }`}
                    >
                      {option}
                    </button>
                  )
                })}
              </div>
            </div>
          ))}

          {error && <p className="text-sm text-red-600">{error}</p>}

          <button
            onClick={() => void submitQuiz()}
            disabled={loading}
            className="inline-flex w-full items-center justify-center rounded-xl bg-blue-600 px-5 py-3 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-60"
          >
            {loading ? 'Submitting...' : 'Submit quiz'}
          </button>
        </div>
      )}

      {result && (
        <div className="space-y-6">
          <div className="rounded-3xl bg-gradient-to-r from-blue-700 to-indigo-600 p-8 text-center text-white">
            <Trophy className="mx-auto mb-3" size={42} />
            <h3 className="text-3xl font-bold">Quiz completed</h3>
            <p className="mt-2 text-blue-100">Your technical assessment result</p>
            <p className="my-5 text-5xl font-bold">{result.percentage}%</p>
            <p className="text-lg">{result.score} / {result.total_questions} correct</p>
          </div>

          <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
            <h3 className="mb-5 text-xl font-bold text-slate-900">Answer explanations</h3>
            {result.results.map((item, index) => (
              <div key={`${item.question_id}-${index}`} className="border-b border-slate-100 py-4 last:border-0">
                <div className="mb-2 flex items-center gap-2">
                  {item.is_correct ? <CheckCircle2 className="text-green-600" size={18} /> : <XCircle className="text-red-500" size={18} />}
                  <p className="font-semibold text-slate-800">Question {index + 1}</p>
                </div>
                <p className="text-sm text-slate-600">Your answer: {item.your_answer || 'Not answered'}</p>
                <p className="text-sm text-slate-600">Correct answer: {item.correct_answer}</p>
                <p className="mt-2 text-sm text-blue-700">Explanation: {item.explanation}</p>
              </div>
            ))}
          </div>

          <button
            onClick={resetQuiz}
            className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-slate-900 px-5 py-3 text-sm font-semibold text-white hover:bg-slate-800"
          >
            <RefreshCcw size={16} /> Try another quiz
          </button>
        </div>
      )}
    </div>
  )
}
