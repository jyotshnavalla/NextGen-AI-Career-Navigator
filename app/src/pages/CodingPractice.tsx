import { useMemo, useState } from 'react'
import {
  Code2,
  Cpu,
  FileCode2,
  Play,
  ShieldAlert,
  Sparkles,
} from 'lucide-react'

type Problem = {
  id: string
  title: string
  difficulty: 'Easy' | 'Medium' | 'Hard'
  category: string
  description: string
  prompt: string
  sampleInput: string
  sampleOutput: string
  starterCode: Record<string, string>
}

const problems: Problem[] = [
  {
    id: 'two-sum',
    title: 'Two Sum',
    difficulty: 'Easy',
    category: 'Arrays',
    description: 'Return the indices of two numbers that add up to the target.',
    prompt: 'Given a list of integers and a target, find the indices of the two values that sum to the target.',
    sampleInput: 'nums = [2, 7, 11, 15], target = 9',
    sampleOutput: '[0, 1]',
    starterCode: {
      Python: 'def two_sum(nums, target):\n    seen = {}\n    for i, value in enumerate(nums):\n        diff = target - value\n        if diff in seen:\n            return [seen[diff], i]\n        seen[value] = i\n    return []\n',
      Java: 'class Solution {\n    public int[] twoSum(int[] nums, int target) {\n        return new int[] {0, 1};\n    }\n}\n',
      'C++': 'vector<int> twoSum(vector<int>& nums, int target) {\n    return {0, 1};\n}\n',
    },
  },
  {
    id: 'valid-parentheses',
    title: 'Valid Parentheses',
    difficulty: 'Medium',
    category: 'Stacks',
    description: 'Check whether the string contains balanced brackets.',
    prompt: 'Return true if every opening bracket has a matching closing bracket in the correct order.',
    sampleInput: 's = "()[]{}"',
    sampleOutput: 'true',
    starterCode: {
      Python: 'def is_valid(s):\n    stack = []\n    pairs = {")": "(", "]": "[", "}": "{"}\n    for ch in s:\n        if ch in pairs.values():\n            stack.append(ch)\n        elif not stack or pairs[ch] != stack.pop():\n            return False\n    return not stack\n',
      Java: 'class Solution {\n    public boolean isValid(String s) {\n        return true;\n    }\n}\n',
      'C++': 'bool isValid(string s) {\n    return true;\n}\n',
    },
  },
  {
    id: 'merge-sorted',
    title: 'Merge Sorted Arrays',
    difficulty: 'Hard',
    category: 'Arrays',
    description: 'Combine two sorted arrays into one sorted array.',
    prompt: 'You are given two sorted arrays. Return a merged sorted array without using extra sorting logic.',
    sampleInput: 'a = [1, 3, 5], b = [2, 4, 6]',
    sampleOutput: '[1, 2, 3, 4, 5, 6]',
    starterCode: {
      Python: 'def merge_sorted(a, b):\n    merged = []\n    i = j = 0\n    while i < len(a) and j < len(b):\n        if a[i] <= b[j]:\n            merged.append(a[i])\n            i += 1\n        else:\n            merged.append(b[j])\n            j += 1\n    return merged + a[i:] + b[j:]\n',
      Java: 'class Solution {\n    public int[] mergeSorted(int[] a, int[] b) {\n        return new int[] {};\n    }\n}\n',
      'C++': 'vector<int> mergeSorted(vector<int> a, vector<int> b) {\n    return {};\n}\n',
    },
  },
]

const languageOptions = ['Python', 'Java', 'C++']

export default function CodingPractice() {
  const [selectedProblemId, setSelectedProblemId] = useState(problems[0].id)
  const [language, setLanguage] = useState('Python')
  const [code, setCode] = useState(problems[0].starterCode.Python)
  const [messages, setMessages] = useState<string[]>([])
  const [history, setHistory] = useState<Array<{ problem: string; status: string; language: string }>>([])

  const selectedProblem = useMemo(
    () => problems.find((problem) => problem.id === selectedProblemId) ?? problems[0],
    [selectedProblemId],
  )

  const handleProblemChange = (problemId: string) => {
    const next = problems.find((problem) => problem.id === problemId) ?? problems[0]
    setSelectedProblemId(next.id)
    setCode(next.starterCode[language] ?? next.starterCode.Python)
    setMessages([])
  }

  const handleLanguageChange = (nextLanguage: string) => {
    setLanguage(nextLanguage)
    const nextCode = selectedProblem.starterCode[nextLanguage] ?? selectedProblem.starterCode.Python
    setCode(nextCode)
  }

  const handlePracticeCheck = () => {
    const trimmed = code.trim()
    if (!trimmed) {
      setMessages(['Write your solution before checking it.'])
      return
    }

    const normalized = trimmed.toLowerCase()
    const checks = [
      'def ',
      'class ',
      'if ',
      'for ',
      'while ',
      'return ',
      'system.out.println',
      'std::',
      'vector',
      'int ',
    ]

    const detected = checks.filter((token) => normalized.includes(token.toLowerCase()))
    const passed = detected.length >= 2

    const practiceNotice = 'Practice-only mode: no external Judge0 service is connected for this project, so this checker validates the structure of your solution instead of running untrusted code in the backend.'

    const message = passed
      ? `Structure check passed. ${practiceNotice}`
      : `Structure check incomplete. Add a function, loop, or return statement before submitting. ${practiceNotice}`

    setMessages([message])
    setHistory((prev) => [
      { problem: selectedProblem.title, status: passed ? 'Good structure' : 'Needs work', language },
      ...prev,
    ].slice(0, 5))
  }

  return (
    <div className="space-y-6">
      <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="mb-3 inline-flex items-center gap-2 rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700">
          <Code2 size={14} /> Coding practice lab
        </div>
        <h2 className="text-2xl font-bold text-slate-900">Coding Practice</h2>
        <p className="mt-2 text-sm text-slate-500">
          Practice core interview problems in Python, Java, or C++. The editor runs in practice-only mode unless an external Judge0 service is configured.
        </p>
      </section>

      <div className="grid gap-6 xl:grid-cols-[1fr_2fr]">
        <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-4 flex items-center gap-2 text-sm font-semibold uppercase tracking-[0.12em] text-slate-500">
            <Cpu size={15} /> Problem set
          </div>
          <div className="space-y-3">
            {problems.map((problem) => (
              <button
                key={problem.id}
                onClick={() => handleProblemChange(problem.id)}
                className={`w-full rounded-2xl border p-4 text-left transition ${
                  selectedProblem.id === problem.id ? 'border-emerald-500 bg-emerald-50' : 'border-slate-200 bg-slate-50 hover:border-emerald-300'
                }`}
              >
                <div className="flex items-center justify-between gap-3">
                  <div>
                    <p className="font-semibold text-slate-900">{problem.title}</p>
                    <p className="text-xs text-slate-500">{problem.category}</p>
                  </div>
                  <span className="rounded-full bg-white px-2 py-1 text-[10px] font-semibold uppercase tracking-[0.12em] text-emerald-700">
                    {problem.difficulty}
                  </span>
                </div>
              </button>
            ))}
          </div>
        </div>

        <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <p className="text-xs font-semibold uppercase tracking-[0.12em] text-emerald-600">{selectedProblem.category}</p>
              <h3 className="mt-1 text-2xl font-bold text-slate-900">{selectedProblem.title}</h3>
            </div>
            <span className="rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-semibold text-emerald-700">{selectedProblem.difficulty}</span>
          </div>

          <div className="mt-5 rounded-2xl bg-slate-50 p-4 text-sm leading-7 text-slate-700">
            <p className="font-semibold text-slate-800">Problem</p>
            <p className="mt-2">{selectedProblem.description}</p>
            <p className="mt-3 text-slate-600">{selectedProblem.prompt}</p>
          </div>

          <div className="mt-5 grid gap-4 md:grid-cols-2">
            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <p className="text-xs font-semibold uppercase tracking-[0.12em] text-slate-500">Sample input</p>
              <pre className="mt-2 whitespace-pre-wrap text-sm text-slate-700">{selectedProblem.sampleInput}</pre>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <p className="text-xs font-semibold uppercase tracking-[0.12em] text-slate-500">Expected output</p>
              <pre className="mt-2 whitespace-pre-wrap text-sm text-slate-700">{selectedProblem.sampleOutput}</pre>
            </div>
          </div>

          <div className="mt-6 flex flex-wrap items-center gap-3">
            <label className="text-sm font-semibold text-slate-700">Language</label>
            <select
              value={language}
              onChange={(event) => handleLanguageChange(event.target.value)}
              className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm outline-none focus:border-emerald-500"
            >
              {languageOptions.map((option) => (
                <option key={option} value={option}>{option}</option>
              ))}
            </select>
          </div>

          <div className="mt-6 rounded-2xl border border-slate-200 bg-slate-950 p-4">
            <div className="mb-3 flex items-center justify-between gap-3 text-xs uppercase tracking-[0.12em] text-slate-300">
              <span className="inline-flex items-center gap-2"><FileCode2 size={14} /> {language} editor</span>
              <span className="inline-flex items-center gap-2 text-amber-300"><ShieldAlert size={14} /> Practice-only</span>
            </div>
            <textarea
              value={code}
              onChange={(event) => setCode(event.target.value)}
              spellCheck={false}
              className="h-72 w-full resize-none rounded-xl border border-slate-700 bg-slate-950 p-4 font-mono text-sm text-slate-100 outline-none"
            />
          </div>

          <div className="mt-6 flex flex-wrap gap-3">
            <button
              onClick={handlePracticeCheck}
              className="inline-flex items-center gap-2 rounded-xl bg-emerald-600 px-4 py-3 text-sm font-semibold text-white hover:bg-emerald-700"
            >
              <Play size={16} /> Run practice check
            </button>
            <button
              onClick={() => setCode(selectedProblem.starterCode[language] ?? selectedProblem.starterCode.Python)}
              className="rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm font-semibold text-slate-700 hover:bg-slate-50"
            >
              Reset template
            </button>
          </div>

          {messages.length > 0 && (
            <div className="mt-6 rounded-2xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">
              {messages.map((message) => (
                <p key={message} className="leading-6">{message}</p>
              ))}
            </div>
          )}

          <div className="mt-6 rounded-2xl border border-slate-200 bg-slate-50 p-4">
            <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-slate-800"><Sparkles size={16} /> Recent attempts</div>
            {history.length === 0 ? (
              <p className="text-sm text-slate-500">No attempts yet. Start with a practice check to track your progress.</p>
            ) : (
              <div className="space-y-2">
                {history.map((attempt, index) => (
                  <div key={`${attempt.problem}-${index}`} className="flex items-center justify-between rounded-xl bg-white px-3 py-2 text-sm text-slate-700">
                    <span>{attempt.problem}</span>
                    <span className="rounded-full bg-emerald-50 px-2 py-1 text-[10px] font-semibold uppercase tracking-[0.12em] text-emerald-700">
                      {attempt.status}
                    </span>
                    <span className="text-xs text-slate-500">{attempt.language}</span>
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
