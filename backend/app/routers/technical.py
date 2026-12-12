import random
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.db import record_quiz_attempt
from app.routers.auth import require_user_id

router = APIRouter(prefix="/api/v1/technical", tags=["Technical Quizzes"])

TECHNICAL_QUESTION_BANK = [
    {
        "id": 101,
        "category": "Python",
        "difficulty": "Easy",
        "question": "Which keyword is used to define a function in Python?",
        "options": ["func", "def", "function", "lambda"],
        "answer": "def",
        "explanation": "Python uses the def keyword to define a function."
    },
    {
        "id": 102,
        "category": "Python",
        "difficulty": "Medium",
        "question": "What is the output of len([1, 2, 3, 4])?",
        "options": ["3", "4", "5", "Error"],
        "answer": "4",
        "explanation": "The list contains four elements, so len() returns 4."
    },
    {
        "id": 103,
        "category": "Java",
        "difficulty": "Easy",
        "question": "Which keyword is used to create a class in Java?",
        "options": ["class", "new", "interface", "object"],
        "answer": "class",
        "explanation": "A Java class is declared using the class keyword."
    },
    {
        "id": 104,
        "category": "Java",
        "difficulty": "Medium",
        "question": "Which of these is a primitive data type in Java?",
        "options": ["String", "Integer", "double", "ArrayList"],
        "answer": "double",
        "explanation": "double is a primitive numeric type in Java."
    },
    {
        "id": 105,
        "category": "C",
        "difficulty": "Easy",
        "question": "Which function is used to print data to the console in C?",
        "options": ["echo()", "print()", "printf()", "output()"],
        "answer": "printf()",
        "explanation": "printf() is the standard library function for formatted output in C."
    },
    {
        "id": 106,
        "category": "C++",
        "difficulty": "Medium",
        "question": "Which operator is used to access a member of an object in C++?",
        "options": [":", "->", ".*", "&"],
        "answer": ".",
        "explanation": "The dot operator accesses members of an object instance in C++."
    },
    {
        "id": 107,
        "category": "SQL",
        "difficulty": "Easy",
        "question": "Which SQL statement retrieves rows from a table?",
        "options": ["GET", "SELECT", "FETCH", "READ"],
        "answer": "SELECT",
        "explanation": "SELECT is the standard SQL statement used to retrieve rows."
    },
    {
        "id": 108,
        "category": "SQL",
        "difficulty": "Medium",
        "question": "Which SQL clause filters rows in a result set?",
        "options": ["GROUP BY", "ORDER BY", "WHERE", "HAVING"],
        "answer": "WHERE",
        "explanation": "WHERE is used to filter rows before aggregation or sorting."
    },
    {
        "id": 109,
        "category": "DBMS",
        "difficulty": "Medium",
        "question": "Which of these is a primary key property?",
        "options": ["It may contain duplicates", "It must be unique", "It can be NULL", "It is always numeric"],
        "answer": "It must be unique",
        "explanation": "A primary key uniquely identifies each row and cannot contain duplicates."
    },
    {
        "id": 110,
        "category": "OOP",
        "difficulty": "Easy",
        "question": "Which concept refers to wrapping data and methods together in a class?",
        "options": ["Polymorphism", "Encapsulation", "Inheritance", "Abstraction"],
        "answer": "Encapsulation",
        "explanation": "Encapsulation bundles data and behavior into a single unit."
    },
    {
        "id": 111,
        "category": "DSA",
        "difficulty": "Medium",
        "question": "Which data structure uses FIFO ordering?",
        "options": ["Stack", "Queue", "Tree", "HashMap"],
        "answer": "Queue",
        "explanation": "A queue processes elements in First-In-First-Out order."
    },
    {
        "id": 112,
        "category": "Operating Systems",
        "difficulty": "Medium",
        "question": "Which scheduling algorithm is based on the shortest execution time first?",
        "options": ["Round Robin", "Priority Scheduling", "SJF", "FCFS"],
        "answer": "SJF",
        "explanation": "SJF (Shortest Job First) chooses the process with the shortest burst time."
    },
    {
        "id": 113,
        "category": "Computer Networks",
        "difficulty": "Medium",
        "question": "Which protocol is primarily used to resolve domain names to IP addresses?",
        "options": ["HTTP", "DNS", "FTP", "SMTP"],
        "answer": "DNS",
        "explanation": "DNS resolves human-readable domain names to IP addresses."
    },
    {
        "id": 114,
        "category": "Software Engineering",
        "difficulty": "Easy",
        "question": "Which model is best known for a sequential software development process?",
        "options": ["Agile", "Waterfall", "Spiral", "Scrum"],
        "answer": "Waterfall",
        "explanation": "Waterfall divides development into linear sequential phases."
    },
    {
        "id": 115,
        "category": "Cloud Computing",
        "difficulty": "Medium",
        "question": "What does IaaS provide to users?",
        "options": ["Ready-made software", "Virtualized computing resources", "Only managed databases", "Mobile app hosting"],
        "answer": "Virtualized computing resources",
        "explanation": "IaaS provides infrastructure such as compute, storage, and networking as virtualized services."
    },
    {
        "id": 116,
        "category": "Machine Learning",
        "difficulty": "Medium",
        "question": "Which metric is most commonly used to evaluate a classification model's accuracy?",
        "options": ["Median", "Mean absolute error", "Accuracy score", "Variance"],
        "answer": "Accuracy score",
        "explanation": "Accuracy measures the proportion of correct predictions across the dataset."
    },
]


class TechnicalSubmission(BaseModel):
    category: str
    difficulty: str = "All"
    duration_seconds: int = 0
    answers: Dict[str, Any]


@router.get("/questions")
def get_questions(category: str = "Python", difficulty: str = "All"):
    filtered = [q for q in TECHNICAL_QUESTION_BANK if q["category"] == category]
    if difficulty != "All":
        filtered = [q for q in filtered if q["difficulty"] == difficulty]
    if not filtered:
        raise HTTPException(status_code=404, detail="No technical questions found for that category and difficulty.")

    selected = random.sample(filtered, min(5, len(filtered)))
    return {
        "total_questions": len(selected),
        "questions": [{
            "id": q["id"],
            "category": q["category"],
            "difficulty": q["difficulty"],
            "question": q["question"],
            "options": q["options"],
        } for q in selected],
    }


@router.post("/submit")
def submit_questions(
    payload: TechnicalSubmission,
    user_id: str = Depends(require_user_id),
):
    category_questions = [q for q in TECHNICAL_QUESTION_BANK if q["category"] == payload.category]
    if not category_questions:
        raise HTTPException(status_code=404, detail="Unknown technical category.")

    selected = category_questions
    if payload.difficulty != "All":
        selected = [q for q in selected if q["difficulty"] == payload.difficulty]

    if not selected:
        raise HTTPException(status_code=404, detail="No questions for the chosen difficulty.")

    score = 0
    results = []
    answer_map = {str(q["id"]): q for q in selected}
    for question_id, answer in payload.answers.items():
        question = answer_map.get(str(question_id))
        if not question:
            continue
        is_correct = str(answer).strip() == str(question["answer"]).strip()
        if is_correct:
            score += 1
        results.append({
            "question_id": question["id"],
            "your_answer": str(answer),
            "correct_answer": question["answer"],
            "is_correct": is_correct,
            "explanation": question["explanation"],
        })

    record_quiz_attempt(
        user_id=user_id,
        category=f"Technical - {payload.category}",
        score=score,
        total_questions=len(selected),
        duration_seconds=max(0, payload.duration_seconds),
        questions_answered=len(results),
    )

    return {
        "score": score,
        "total_questions": len(selected),
        "percentage": round((score / max(len(selected), 1)) * 100),
        "results": results,
    }
