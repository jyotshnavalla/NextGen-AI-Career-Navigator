
import { useEffect, useState } from "react";
import {
  Brain,
  Clock,
  CheckCircle2,
  XCircle,
  Trophy,
  ArrowRight,
  RotateCcw,
  BookOpen,
} from "lucide-react";
import { apiFetch, getAuthUserId } from "../lib/api";

const API_URL = "http://127.0.0.1:8000/api/v1/aptitude";

interface Question {
  id: number;
  category: string;
  difficulty: string;
  question: string;
  options: string[];
}

interface QuizResult {
  score: number;
  total_questions: number;
  percentage: number;
  results: {
    question_id: number;
    your_answer: string;
    correct_answer: string;
    is_correct: boolean;
    explanation: string;
  }[];
}

interface QuestionsResponse {
  total_questions: number;
  difficulty_mixed: boolean;
  cycle_reset: boolean;
  questions: Question[];
}

const categories = [
  "Quantitative Aptitude",
  "Logical Reasoning",
  "Verbal Ability",
  "Data Interpretation",
];

export default function AptitudePractice() {
  const [category, setCategory] = useState(categories[0]);
  const [difficulty, setDifficulty] = useState("All");
  const [questions, setQuestions] = useState<Question[]>([]);
  const [difficultyMixed, setDifficultyMixed] = useState(false);
  const [cycleReset, setCycleReset] = useState(false);
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [result, setResult] = useState<QuizResult | null>(null);
  const [started, setStarted] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [timeLeft, setTimeLeft] = useState(15 * 60);

  useEffect(() => {
    if (!started || result || timeLeft <= 0) return;

    const timer = window.setInterval(() => {
      setTimeLeft((previous) => Math.max(0, previous - 1));
    }, 1000);

    return () => window.clearInterval(timer);
  }, [started, result, timeLeft]);

  const formatTime = (seconds: number) => {
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;
    return `${String(minutes).padStart(2, "0")}:${String(
      remainingSeconds
    ).padStart(2, "0")}`;
  };

  const startQuiz = async () => {
    setLoading(true);
    setError("");
    setResult(null);
    setAnswers({});
    setQuestions([]);
    setDifficultyMixed(false);
    setCycleReset(false);
    setTimeLeft(15 * 60);

    const historyKey = `nextgen-aptitude-seen:${getAuthUserId() ?? "unknown-user"}:${category}`;
    let seenIds: number[];
    try {
      const savedHistory = localStorage.getItem(historyKey);
      const parsedHistory: unknown = savedHistory ? JSON.parse(savedHistory) : [];
      if (!Array.isArray(parsedHistory) || parsedHistory.some((id) => !Number.isInteger(id))) {
        throw new Error("Invalid quiz history.");
      }
      seenIds = parsedHistory as number[];
    } catch {
      setError("Could not read quiz history from browser storage. Enable site storage and retry.");
      setLoading(false);
      return;
    }

    try {
      const params = new URLSearchParams({ category });

      if (difficulty !== "All") {
        params.append("difficulty", difficulty);
      }
      if (seenIds.length) {
        params.append("exclude_ids", seenIds.join(","));
      }

      const response = await apiFetch(
        `${API_URL}/questions?${params.toString()}`
      );

      if (!response.ok) {
        throw new Error("Could not load questions.");
      }

      const data: QuestionsResponse = await response.json();

      if (data.questions.length !== 10) {
        setError("This quiz needs 10 questions. Please try another category.");
        return;
      }

      const nextSeenIds = new Set(data.cycle_reset ? [] : seenIds);
      data.questions.forEach((question) => nextSeenIds.add(question.id));
      try {
        localStorage.setItem(historyKey, JSON.stringify([...nextSeenIds]));
      } catch {
        setError("Could not save quiz history in browser storage. Enable site storage and retry.");
        return;
      }

      setQuestions(data.questions);
      setDifficultyMixed(data.difficulty_mixed);
      setCycleReset(data.cycle_reset);
      setStarted(true);
    } catch {
      setError(
        "Unable to connect to NextGen Career. Make sure the backend is running."
      );
    } finally {
      setLoading(false);
    }
  };

  const selectAnswer = (questionId: number, answer: string) => {
    if (result || timeLeft === 0) return;

    setAnswers((previous) => ({
      ...previous,
      [questionId]: answer,
    }));
  };

  const submitQuiz = async () => {
    if (!questions.length || result || loading) return;

    if (Object.keys(answers).length === 0) {
      setError("Please answer at least one question before submitting.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const response = await apiFetch(`${API_URL}/submit`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          category,
          duration_seconds: Math.min(15 * 60, 15 * 60 - timeLeft),
          answers: Object.fromEntries(
            questions.map((question) => [
              question.id,
              answers[question.id] ?? "",
            ])
          ),
        }),
      });

      if (!response.ok) {
        throw new Error("Quiz submission failed.");
      }

      const data: QuizResult = await response.json();
      setResult(data);
    } catch {
      setError("Unable to submit your quiz. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const resetQuiz = () => {
    setStarted(false);
    setQuestions([]);
    setDifficultyMixed(false);
    setCycleReset(false);
    setAnswers({});
    setResult(null);
    setError("");
    setTimeLeft(15 * 60);
  };

  const answeredCount = Object.keys(answers).length;

  return (
    <div className="min-h-screen bg-slate-50 p-6 md:p-10">
      <div className="mx-auto max-w-5xl">

        <div className="mb-8">
          <div className="mb-2 flex items-center gap-2 text-sm font-medium text-violet-600">
            <Brain size={18} />
            Career Preparation
          </div>

          <h1 className="text-3xl font-bold text-slate-900">
            Aptitude Practice
          </h1>

          <p className="mt-2 text-slate-500">
            Improve your problem-solving skills and prepare for placement
            assessments.
          </p>
        </div>

        {!started && !result && (
          <div className="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">
            <div className="mb-6 flex items-center gap-3">
              <div className="rounded-2xl bg-violet-100 p-3 text-violet-600">
                <BookOpen size={28} />
              </div>
              <div>
                <h2 className="text-xl font-bold text-slate-900">
                  Start a practice test
                </h2>
                <p className="text-sm text-slate-500">
                  Each attempt has 10 questions. Your selected difficulty is prioritized, with other levels added if needed.
                </p>
              </div>
            </div>

            <label className="mb-2 block text-sm font-semibold text-slate-700">
              Select category
            </label>

            <select
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              className="mb-6 w-full rounded-xl border border-slate-300 bg-white p-3 outline-none focus:border-violet-500"
            >
              {categories.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>

            <label className="mb-2 block text-sm font-semibold text-slate-700">
              Select difficulty
            </label>

            <select
              value={difficulty}
              onChange={(e) => setDifficulty(e.target.value)}
              className="mb-6 w-full rounded-xl border border-slate-300 bg-white p-3 outline-none focus:border-violet-500"
            >
              <option value="All">All levels</option>
              <option value="Easy">Easy</option>
              <option value="Medium">Medium</option>
              <option value="Hard">Hard</option>
            </select>

            <div className="mb-6 grid grid-cols-2 gap-4">
              <div className="rounded-xl bg-violet-50 p-4">
                <Clock className="mb-2 text-violet-600" />
                <p className="font-semibold text-slate-800">15 minutes</p>
                <p className="text-xs text-slate-500">Time limit</p>
              </div>

              <div className="rounded-xl bg-violet-50 p-4">
                <Brain className="mb-2 text-violet-600" />
                <p className="font-semibold text-slate-800">
                  Multiple choice
                </p>
                <p className="text-xs text-slate-500">Question format</p>
              </div>
            </div>

            {error && (
              <p className="mb-4 text-sm text-red-600">{error}</p>
            )}

            <button
              onClick={startQuiz}
              disabled={loading}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-violet-600 px-6 py-4 font-semibold text-white transition hover:bg-violet-700 disabled:opacity-50"
            >
              {loading ? "Loading questions..." : "Start Quiz"}
              <ArrowRight size={18} />
            </button>
          </div>
        )}

        {started && !result && (
          <>
            <div className="mb-6 flex flex-wrap items-center justify-between gap-4 rounded-2xl bg-white p-5 shadow-sm">
              <div>
                <p className="text-sm text-slate-500">{category}</p>
                <p className="font-bold text-slate-900">
                  {difficulty === "All"
                    ? "All difficulty levels"
                    : difficultyMixed
                      ? `${difficulty} focus · mixed levels`
                      : `${difficulty} level`}
                </p>
              </div>

              <div className="flex items-center gap-2 font-bold text-violet-700">
                <Clock size={20} />
                {formatTime(timeLeft)}
              </div>

              <div className="text-sm font-semibold text-slate-600">
                {answeredCount}/{questions.length} answered · 10 questions
              </div>
            </div>

            {cycleReset && (
              <p className="mb-5 rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
                You have seen all the questions in this category. This attempt starts a fresh question cycle.
              </p>
            )}

            <div className="mb-6 h-2 overflow-hidden rounded-full bg-slate-200">
              <div
                className="h-full rounded-full bg-violet-600 transition-all"
                style={{
                  width: `${(answeredCount / questions.length) * 100}%`,
                }}
              />
            </div>

            {questions.map((question, index) => (
              <div
                key={question.id}
                className="mb-5 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
              >
                <p className="mb-3 text-sm font-semibold text-violet-600">
                  QUESTION {index + 1} · {question.difficulty}
                </p>

                <h3 className="mb-5 text-lg font-semibold text-slate-900">
                  {question.question}
                </h3>

                <div className="grid gap-3 sm:grid-cols-2">
                  {question.options.map((option) => {
                    const selected = answers[question.id] === option;

                    return (
                      <button
                        key={option}
                        onClick={() => selectAnswer(question.id, option)}
                        disabled={timeLeft === 0}
                        className={`rounded-xl border p-4 text-left transition ${
                          selected
                            ? "border-violet-600 bg-violet-50 text-violet-700"
                            : "border-slate-200 hover:border-violet-400"
                        }`}
                      >
                        <span className="font-medium">{option}</span>
                      </button>
                    );
                  })}
                </div>
              </div>
            ))}

            {error && (
              <p className="mb-4 text-sm text-red-600">{error}</p>
            )}

            {timeLeft === 0 && (
              <p className="mb-4 font-semibold text-red-600">
                Time is up! Submit your answers to see your results.
              </p>
            )}

            <button
              onClick={submitQuiz}
              disabled={loading}
              className="w-full rounded-xl bg-violet-600 p-4 font-semibold text-white hover:bg-violet-700 disabled:opacity-50"
            >
              {loading ? "Submitting..." : "Submit Quiz"}
            </button>
          </>
        )}

        {result && (
          <div className="space-y-6">
            <div className="rounded-3xl bg-gradient-to-r from-violet-700 to-purple-600 p-8 text-center text-white">
              <Trophy className="mx-auto mb-3" size={48} />
              <h2 className="text-3xl font-bold">Quiz Completed!</h2>
              <p className="mt-2 text-violet-100">Your practice results</p>

              <p className="my-5 text-6xl font-bold">
                {result.percentage}%
              </p>

              <p className="text-lg">
                {result.score} / {result.total_questions} correct answers
              </p>
            </div>

            <div className="rounded-2xl bg-white p-6 shadow-sm">
              <h3 className="mb-5 text-xl font-bold text-slate-900">
                Answer explanations
              </h3>

              {result.results.map((item, index) => (
                <div
                  key={item.question_id}
                  className="border-b border-slate-100 py-4 last:border-0"
                >
                  <div className="mb-2 flex items-center gap-2">
                    {item.is_correct ? (
                      <CheckCircle2 className="text-green-600" />
                    ) : (
                      <XCircle className="text-red-500" />
                    )}

                    <p className="font-semibold text-slate-800">
                      Question {index + 1}
                    </p>
                  </div>

                  <p className="text-sm text-slate-600">
                    Your answer: {item.your_answer}
                  </p>

                  <p className="text-sm text-slate-600">
                    Correct answer: {item.correct_answer}
                  </p>

                  <p className="mt-2 text-sm text-violet-700">
                    Explanation: {item.explanation}
                  </p>
                </div>
              ))}
            </div>

            <button
              onClick={resetQuiz}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-violet-600 p-4 font-semibold text-white hover:bg-violet-700"
            >
              <RotateCcw size={18} />
              Practice Again
            </button>
          </div>
        )}

      </div>
    </div>
  );
}
