import { useMemo, useState } from 'react'
import {
  Briefcase,
  Mic,
  Sparkles,
  Trophy,
} from 'lucide-react'

type InterviewCategory = 'HR' | 'Technical' | 'Role-based' | 'Company prep'

type InterviewQuestion = {
  id: number
  category: InterviewCategory
  prompt: string
  focus: string
}

const questionBank: InterviewQuestion[] = [
  { id: 1, category: 'HR', prompt: 'Tell me about yourself and why you are interested in this company.', focus: 'Communication and motivation' },
  { id: 2, category: 'HR', prompt: 'Describe a time you handled a challenge or disagreement at work or in a team.', focus: 'Problem solving and teamwork' },
  { id: 3, category: 'Technical', prompt: 'Explain the difference between a stack and a queue and where each is used.', focus: 'Core CS fundamentals' },
  { id: 4, category: 'Technical', prompt: 'How would you explain the difference between SQL joins and database normalization?', focus: 'Data modeling and query logic' },
  { id: 5, category: 'Role-based', prompt: 'How would you plan your first 90 days as a software engineer in a product company?', focus: 'Ownership and execution' },
  { id: 6, category: 'Role-based', prompt: 'How would you improve the performance of a slow web application in production?', focus: 'System design and performance' },
  { id: 7, category: 'Company prep', prompt: 'What would you do to research a company before an interview?', focus: 'Preparation and fit' },
  { id: 8, category: 'Company prep', prompt: 'How do you align your resume and values to the role you are applying for?', focus: 'Position fit and clarity' },
]

const categories: InterviewCategory[] = ['HR', 'Technical', 'Role-based', 'Company prep']

export default function MockInterviews() {
  const [category, setCategory] = useState<InterviewCategory>('HR')
  const [question, setQuestion] = useState<InterviewQuestion | null>(questionBank[0])
  const [answer, setAnswer] = useState('')
  const [feedback, setFeedback] = useState('')
  const [history, setHistory] = useState<Array<{ question: string; outcome: string; score: number }>>([])

  const filteredQuestions = useMemo(
    () => questionBank.filter((item) => item.category === category),
    [category],
  )

  const pickQuestion = () => {
    const pool = filteredQuestions.length ? filteredQuestions : questionBank
    const nextQuestion = pool[Math.floor(Math.random() * pool.length)]
    setQuestion(nextQuestion)
    setAnswer('')
    setFeedback('')
  }

  const submitAnswer = () => {
    if (!question) return
    if (!answer.trim()) {
      setFeedback('Write an answer before submitting. Add clear examples and a structured response.')
      return
    }

    const wordCount = answer.trim().split(/\s+/).length
    const keywords = ['example', 'team', 'result', 'process', 'improvement', 'goal', 'challenge', 'communication']
    const match = keywords.filter((keyword) => answer.toLowerCase().includes(keyword)).length
    const score = Math.min(100, Math.max(40, Math.round((wordCount / 60) * 60 + match * 8)))

    const suggestions = [
      'Start with a short overview, then explain the action and the outcome.',
      'Use STAR: Situation, Task, Action, Result.',
      'Mention measurable impact such as time saved, quality improved, or users impacted.',
    ]

    const outcome = score >= 75 ? 'Strong answer' : score >= 55 ? 'Good start' : 'Needs more depth'
    setFeedback(
      `Your answer scored ${score}/100. ${outcome}. ${suggestions[0]} ${suggestions[1]} ${suggestions[2]}`,
    )
    setHistory((prev) => [{ question: question.prompt, outcome, score }, ...prev].slice(0, 5))
  }

  return (
    <div className="space-y-6">
      <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="mb-3 inline-flex items-center gap-2 rounded-full bg-orange-50 px-3 py-1 text-xs font-semibold text-orange-700">
          <Mic size={14} /> Interview rehearsal
        </div>
        <h2 className="text-2xl font-bold text-slate-900">Mock Interview Practice</h2>
        <p className="mt-2 text-sm text-slate-500">
          Practice HR, technical, and role-based questions with guided feedback. This is text-based mock interview preparation; it is not connected to a live AI evaluator.
        </p>
      </section>

      <div className="grid gap-6 xl:grid-cols-[0.8fr_1.8fr]">
        <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-4 flex items-center gap-2 text-sm font-semibold uppercase tracking-[0.12em] text-slate-500">
            <Briefcase size={15} /> Interview types
          </div>
          <div className="space-y-3">
            {categories.map((item) => (
              <button
                key={item}
                onClick={() => setCategory(item)}
                className={`w-full rounded-2xl border p-3 text-left text-sm font-medium ${
                  category === item ? 'border-orange-500 bg-orange-50 text-orange-700' : 'border-slate-200 bg-slate-50 text-slate-700'
                }`}
              >
                {item}
              </button>
            ))}
          </div>

          <button
            onClick={pickQuestion}
            className="mt-6 inline-flex w-full items-center justify-center gap-2 rounded-xl bg-orange-600 px-4 py-3 text-sm font-semibold text-white hover:bg-orange-700"
          >
            <Sparkles size={16} /> New prompt
          </button>
        </div>

        <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
          {question && (
            <>
              <div className="mb-4 flex items-center justify-between gap-3">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-[0.12em] text-orange-600">{question.category}</p>
                  <h3 className="mt-2 text-xl font-bold text-slate-900">Interview prompt</h3>
                </div>
                <span className="rounded-full bg-orange-50 px-2.5 py-1 text-xs font-semibold text-orange-700">{question.focus}</span>
              </div>

              <div className="rounded-2xl bg-slate-50 p-4 text-sm leading-7 text-slate-700">
                {question.prompt}
              </div>

              <textarea
                value={answer}
                onChange={(event) => setAnswer(event.target.value)}
                placeholder="Write your response here..."
                className="mt-5 h-52 w-full resize-none rounded-2xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-700 outline-none focus:border-orange-400"
              />

              <div className="mt-5 flex flex-wrap gap-3">
                <button
                  onClick={submitAnswer}
                  className="rounded-xl bg-orange-600 px-4 py-3 text-sm font-semibold text-white hover:bg-orange-700"
                >
                  Submit answer
                </button>
                <button
                  onClick={() => setAnswer('')}
                  className="rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm font-semibold text-slate-700 hover:bg-slate-50"
                >
                  Clear
                </button>
              </div>

              {feedback && (
                <div className="mt-6 rounded-2xl border border-green-200 bg-green-50 p-4 text-sm text-green-900">
                  {feedback}
                </div>
              )}
            </>
          )}

          <div className="mt-7 rounded-2xl border border-slate-200 bg-slate-50 p-4">
            <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-slate-800"><Trophy size={16} /> Recent practice history</div>
            {history.length === 0 ? (
              <p className="text-sm text-slate-500">No submissions yet. Practice once to see feedback trends.</p>
            ) : (
              <div className="space-y-2">
                {history.map((item, index) => (
                  <div key={`${item.question}-${index}`} className="flex items-center justify-between rounded-xl bg-white px-3 py-2 text-sm text-slate-700">
                    <span className="line-clamp-1">{item.question}</span>
                    <div className="flex items-center gap-2">
                      <span className="rounded-full bg-orange-50 px-2 py-1 text-[10px] font-semibold uppercase tracking-[0.12em] text-orange-700">{item.outcome}</span>
                      <span className="text-xs text-slate-500">{item.score}/100</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
