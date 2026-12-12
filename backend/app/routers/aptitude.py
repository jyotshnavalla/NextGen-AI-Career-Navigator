
import random

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

from app.db import record_quiz_attempt
from app.routers.auth import require_user_id

router = APIRouter(
    prefix="/api/v1/aptitude",
    tags=["Aptitude Practice"]
)

# Original sample questions for the career preparation platform.
QUESTION_BANK = [
    {
        "id": 1,
        "category": "Quantitative Aptitude",
        "difficulty": "Easy",
        "question": "What is 20% of 250?",
        "options": ["25", "40", "50", "60"],
        "answer": "50",
        "explanation": "20/100 × 250 = 50."
    },
    {
        "id": 2,
        "category": "Quantitative Aptitude",
        "difficulty": "Medium",
        "question": "A number increases from 80 to 100. What is the percentage increase?",
        "options": ["20%", "25%", "30%", "40%"],
        "answer": "25%",
        "explanation": "Increase = 20. Percentage = (20/80) × 100 = 25%."
    },
    {
        "id": 3,
        "category": "Logical Reasoning",
        "difficulty": "Easy",
        "question": "Find the next number: 2, 4, 8, 16, ?",
        "options": ["20", "24", "32", "36"],
        "answer": "32",
        "explanation": "Each number is multiplied by 2."
    },
    {
        "id": 4,
        "category": "Logical Reasoning",
        "difficulty": "Medium",
        "question": "If CAT is coded as DBU, how is DOG coded?",
        "options": ["EPH", "EOG", "FPH", "DPH"],
        "answer": "EPH",
        "explanation": "Each letter is replaced by the next alphabet letter."
    },
    {
        "id": 5,
        "category": "Verbal Ability",
        "difficulty": "Easy",
        "question": "Choose the synonym of 'Rapid'.",
        "options": ["Slow", "Quick", "Weak", "Late"],
        "answer": "Quick",
        "explanation": "Rapid means happening or moving quickly."
    },
    {
        "id": 6,
        "category": "Verbal Ability",
        "difficulty": "Medium",
        "question": "Choose the grammatically correct sentence.",
        "options": [
            "She go to college.",
            "She going to college.",
            "She goes to college.",
            "She gone to college."
        ],
        "answer": "She goes to college.",
        "explanation": "With the singular subject 'She', use 'goes' in the simple present tense."
    },
    {
        "id": 7,
        "category": "Data Interpretation",
        "difficulty": "Easy",
        "question": "A company sold 100 laptops in January and 150 in February. How many laptops were sold in total?",
        "options": ["200", "225", "250", "275"],
        "answer": "250",
        "explanation": "100 + 150 = 250 laptops."
    },
    {
        "id": 8,
        "category": "Data Interpretation",
        "difficulty": "Medium",
        "question": "A student scored 72, 80 and 88 in three tests. What is the average?",
        "options": ["78", "80", "82", "84"],
        "answer": "80",
        "explanation": "(72 + 80 + 88) / 3 = 80."
    },
    {
        "id": 9,
        "category": "Quantitative Aptitude",
        "difficulty": "Easy",
        "question": "A shirt costs ₹800 and is discounted by 10%. What is the sale price?",
        "options": ["₹700", "₹720", "₹740", "₹760"],
        "answer": "₹720",
        "explanation": "10% of ₹800 is ₹80, so the sale price is ₹800 - ₹80 = ₹720."
    },
    {
        "id": 10,
        "category": "Quantitative Aptitude",
        "difficulty": "Easy",
        "question": "What is the ratio of 12 to 18 in simplest form?",
        "options": ["2:3", "3:2", "4:5", "6:9"],
        "answer": "2:3",
        "explanation": "Divide both terms by their greatest common divisor, 6."
    },
    {
        "id": 11,
        "category": "Quantitative Aptitude",
        "difficulty": "Medium",
        "question": "A car travels 150 km in 3 hours. What is its average speed?",
        "options": ["40 km/h", "45 km/h", "50 km/h", "55 km/h"],
        "answer": "50 km/h",
        "explanation": "Average speed = distance / time = 150 / 3 = 50 km/h."
    },
    {
        "id": 12,
        "category": "Quantitative Aptitude",
        "difficulty": "Medium",
        "question": "If 5 notebooks cost ₹125, how much do 8 notebooks cost at the same rate?",
        "options": ["₹180", "₹190", "₹200", "₹210"],
        "answer": "₹200",
        "explanation": "Each notebook costs ₹125 / 5 = ₹25; 8 cost 8 × ₹25 = ₹200."
    },
    {
        "id": 13,
        "category": "Quantitative Aptitude",
        "difficulty": "Hard",
        "question": "A sum of ₹5,000 earns simple interest at 8% per year for 2 years. What is the interest?",
        "options": ["₹600", "₹700", "₹800", "₹900"],
        "answer": "₹800",
        "explanation": "Simple interest = principal × rate × time / 100 = 5000 × 8 × 2 / 100."
    },
    {
        "id": 14,
        "category": "Quantitative Aptitude",
        "difficulty": "Hard",
        "question": "A can complete a task in 6 days and B in 3 days. How long do they take working together?",
        "options": ["1 day", "2 days", "3 days", "4 days"],
        "answer": "2 days",
        "explanation": "Their combined rate is 1/6 + 1/3 = 1/2 of the task per day."
    },
    {
        "id": 15,
        "category": "Quantitative Aptitude",
        "difficulty": "Easy",
        "question": "What is the least common multiple of 4 and 6?",
        "options": ["8", "10", "12", "24"],
        "answer": "12",
        "explanation": "12 is the smallest positive number divisible by both 4 and 6."
    },
    {
        "id": 16,
        "category": "Quantitative Aptitude",
        "difficulty": "Medium",
        "question": "A number divided by 7 leaves a remainder of 3. What remainder does twice the number leave when divided by 7?",
        "options": ["1", "3", "5", "6"],
        "answer": "6",
        "explanation": "Twice the remainder is 2 × 3 = 6, which is less than 7."
    },
    {
        "id": 17,
        "category": "Logical Reasoning",
        "difficulty": "Easy",
        "question": "Find the next number: 5, 10, 15, 20, ?",
        "options": ["22", "24", "25", "30"],
        "answer": "25",
        "explanation": "The sequence increases by 5 each time."
    },
    {
        "id": 18,
        "category": "Logical Reasoning",
        "difficulty": "Easy",
        "question": "Which item does not belong with the others?",
        "options": ["Triangle", "Square", "Circle", "Cube"],
        "answer": "Cube",
        "explanation": "A cube is three-dimensional; the other shapes are two-dimensional."
    },
    {
        "id": 19,
        "category": "Logical Reasoning",
        "difficulty": "Medium",
        "question": "All roses are flowers. Some flowers fade quickly. Which statement must be true?",
        "options": ["All roses fade quickly.", "Some roses fade quickly.", "All roses are flowers.", "No flowers are roses."],
        "answer": "All roses are flowers.",
        "explanation": "This directly follows from the first statement; the other options are not guaranteed."
    },
    {
        "id": 20,
        "category": "Logical Reasoning",
        "difficulty": "Medium",
        "question": "If each letter is shifted forward by one, how is CODE written?",
        "options": ["DPEF", "BNCD", "DPDF", "EPEF"],
        "answer": "DPEF",
        "explanation": "Move each letter forward one place: C→D, O→P, D→E, E→F."
    },
    {
        "id": 21,
        "category": "Logical Reasoning",
        "difficulty": "Hard",
        "question": "A is taller than B. C is taller than A. D is shorter than B. Who is the tallest?",
        "options": ["A", "B", "C", "D"],
        "answer": "C",
        "explanation": "C is taller than A, and A is already taller than B and D."
    },
    {
        "id": 22,
        "category": "Logical Reasoning",
        "difficulty": "Hard",
        "question": "Find the next number: 2, 6, 12, 20, 30, ?",
        "options": ["36", "40", "42", "44"],
        "answer": "42",
        "explanation": "The terms are n × (n + 1): 1×2, 2×3, ..., so the next is 6×7."
    },
    {
        "id": 23,
        "category": "Logical Reasoning",
        "difficulty": "Easy",
        "question": "If today is Monday, what day will it be three days from today?",
        "options": ["Tuesday", "Wednesday", "Thursday", "Friday"],
        "answer": "Thursday",
        "explanation": "Tuesday is one day later, Wednesday two, and Thursday three."
    },
    {
        "id": 24,
        "category": "Logical Reasoning",
        "difficulty": "Medium",
        "question": "Complete the pattern: AZ, BY, CX, ?",
        "options": ["DW", "DX", "EW", "DV"],
        "answer": "DW",
        "explanation": "The first letter moves forward while the second moves backward."
    },
    {
        "id": 25,
        "category": "Verbal Ability",
        "difficulty": "Easy",
        "question": "Choose the antonym of 'Expand'.",
        "options": ["Enlarge", "Extend", "Contract", "Increase"],
        "answer": "Contract",
        "explanation": "Contract means to become smaller, the opposite of expand."
    },
    {
        "id": 26,
        "category": "Verbal Ability",
        "difficulty": "Easy",
        "question": "Choose the correctly spelled word.",
        "options": ["Accomodate", "Acommodate", "Accommodate", "Acomodate"],
        "answer": "Accommodate",
        "explanation": "The correct spelling has two c's and two m's."
    },
    {
        "id": 27,
        "category": "Verbal Ability",
        "difficulty": "Medium",
        "question": "Choose the word closest in meaning to 'Concise'.",
        "options": ["Brief", "Confusing", "Detailed", "Uncertain"],
        "answer": "Brief",
        "explanation": "Concise means giving information clearly in few words."
    },
    {
        "id": 28,
        "category": "Verbal Ability",
        "difficulty": "Medium",
        "question": "Complete the sentence: Neither the manager nor the employees ___ available.",
        "options": ["is", "was", "are", "has"],
        "answer": "are",
        "explanation": "With 'neither...nor', the verb agrees with the nearer subject, 'employees'."
    },
    {
        "id": 29,
        "category": "Verbal Ability",
        "difficulty": "Hard",
        "question": "Choose the correctly punctuated sentence.",
        "options": [
            "After the meeting we reviewed, the proposal.",
            "After the meeting, we reviewed the proposal.",
            "After, the meeting we reviewed the proposal.",
            "After the meeting we, reviewed the proposal."
        ],
        "answer": "After the meeting, we reviewed the proposal.",
        "explanation": "A comma follows the introductory phrase; no other internal comma is needed."
    },
    {
        "id": 30,
        "category": "Verbal Ability",
        "difficulty": "Hard",
        "question": "What does the phrase 'break the ice' mean?",
        "options": ["End a discussion", "Begin a friendly conversation", "Make a serious mistake", "Avoid meeting people"],
        "answer": "Begin a friendly conversation",
        "explanation": "The idiom means easing tension or starting a conversation in a social setting."
    },
    {
        "id": 31,
        "category": "Verbal Ability",
        "difficulty": "Easy",
        "question": "Choose the correct plural form of 'analysis'.",
        "options": ["Analysises", "Analysis", "Analyses", "Analysi"],
        "answer": "Analyses",
        "explanation": "The plural of analysis is analyses."
    },
    {
        "id": 32,
        "category": "Verbal Ability",
        "difficulty": "Medium",
        "question": "Choose the correct word: The new policy may ___ employee attendance.",
        "options": ["effect", "affect", "effects", "affects"],
        "answer": "affect",
        "explanation": "Affect is the verb meaning to influence."
    },
    {
        "id": 33,
        "category": "Data Interpretation",
        "difficulty": "Easy",
        "question": "A store sold 20 pens on Monday and 30 on Tuesday. How many pens were sold?",
        "options": ["40", "45", "50", "60"],
        "answer": "50",
        "explanation": "20 + 30 = 50 pens."
    },
    {
        "id": 34,
        "category": "Data Interpretation",
        "difficulty": "Easy",
        "question": "A chart shows 40 students in Class A and 35 in Class B. How many more students are in A?",
        "options": ["3", "5", "7", "10"],
        "answer": "5",
        "explanation": "40 - 35 = 5 students."
    },
    {
        "id": 35,
        "category": "Data Interpretation",
        "difficulty": "Medium",
        "question": "A shop's sales rose from ₹40,000 to ₹50,000. What was the percentage increase?",
        "options": ["20%", "25%", "30%", "40%"],
        "answer": "25%",
        "explanation": "The increase is ₹10,000; 10,000 / 40,000 × 100 = 25%."
    },
    {
        "id": 36,
        "category": "Data Interpretation",
        "difficulty": "Medium",
        "question": "A bus used 18 litres of fuel for 216 km. How many kilometres did it travel per litre?",
        "options": ["10 km", "11 km", "12 km", "14 km"],
        "answer": "12 km",
        "explanation": "216 / 18 = 12 kilometres per litre."
    },
    {
        "id": 37,
        "category": "Data Interpretation",
        "difficulty": "Hard",
        "question": "A company's quarterly revenues were ₹10L, ₹12L, ₹14L and ₹16L. What was the average quarterly revenue?",
        "options": ["₹12L", "₹13L", "₹14L", "₹15L"],
        "answer": "₹13L",
        "explanation": "(10 + 12 + 14 + 16) / 4 = ₹13L."
    },
    {
        "id": 38,
        "category": "Data Interpretation",
        "difficulty": "Hard",
        "question": "A product's price rose from ₹200 to ₹250, then fell by 20%. What is its final price?",
        "options": ["₹190", "₹200", "₹210", "₹220"],
        "answer": "₹200",
        "explanation": "20% of ₹250 is ₹50; ₹250 - ₹50 = ₹200."
    },
    {
        "id": 39,
        "category": "Data Interpretation",
        "difficulty": "Easy",
        "question": "A team scored 8, 6 and 10 goals in three games. How many goals did it score in total?",
        "options": ["22", "24", "26", "28"],
        "answer": "24",
        "explanation": "8 + 6 + 10 = 24 goals."
    },
    {
        "id": 40,
        "category": "Data Interpretation",
        "difficulty": "Medium",
        "question": "A survey of 200 people found that 60 prefer tea. What percentage prefer tea?",
        "options": ["20%", "25%", "30%", "35%"],
        "answer": "30%",
        "explanation": "60 / 200 × 100 = 30%."
    },
    {
        "id": 41,
        "category": "Quantitative Aptitude",
        "difficulty": "Easy",
        "question": "What is 15% of 200?",
        "options": ["20", "25", "30", "35"],
        "answer": "30",
        "explanation": "15% of 200 = 0.15 × 200 = 30."
    },
    {
        "id": 42,
        "category": "Quantitative Aptitude",
        "difficulty": "Easy",
        "question": "What is the perimeter of a rectangle with length 8 cm and width 5 cm?",
        "options": ["13 cm", "26 cm", "40 cm", "80 cm"],
        "answer": "26 cm",
        "explanation": "Perimeter = 2 × (8 + 5) = 26 cm."
    },
    {
        "id": 43,
        "category": "Quantitative Aptitude",
        "difficulty": "Easy",
        "question": "What is the next multiple of 9 after 63?",
        "options": ["69", "70", "72", "81"],
        "answer": "72",
        "explanation": "63 + 9 = 72."
    },
    {
        "id": 44,
        "category": "Quantitative Aptitude",
        "difficulty": "Medium",
        "question": "An item bought for ₹500 is sold for ₹600. What is the profit percentage?",
        "options": ["10%", "15%", "20%", "25%"],
        "answer": "20%",
        "explanation": "Profit = ₹100; profit percentage = 100 / 500 × 100 = 20%."
    },
    {
        "id": 45,
        "category": "Quantitative Aptitude",
        "difficulty": "Medium",
        "question": "The average of 6, 10 and 14 is:",
        "options": ["8", "10", "12", "14"],
        "answer": "10",
        "explanation": "(6 + 10 + 14) / 3 = 10."
    },
    {
        "id": 46,
        "category": "Quantitative Aptitude",
        "difficulty": "Medium",
        "question": "Solve for x: 3x + 5 = 20.",
        "options": ["3", "5", "7", "15"],
        "answer": "5",
        "explanation": "Subtract 5 to get 3x = 15, then divide by 3."
    },
    {
        "id": 47,
        "category": "Quantitative Aptitude",
        "difficulty": "Hard",
        "question": "A train 120 m long passes a pole in 6 seconds. What is its speed?",
        "options": ["60 km/h", "72 km/h", "80 km/h", "90 km/h"],
        "answer": "72 km/h",
        "explanation": "Speed = 120 / 6 = 20 m/s; 20 × 3.6 = 72 km/h."
    },
    {
        "id": 48,
        "category": "Quantitative Aptitude",
        "difficulty": "Hard",
        "question": "If x:y = 3:5 and y = 20, what is x?",
        "options": ["8", "10", "12", "15"],
        "answer": "12",
        "explanation": "Five ratio parts equal 20, so one part is 4 and x = 3 × 4 = 12."
    },
    {
        "id": 49,
        "category": "Quantitative Aptitude",
        "difficulty": "Hard",
        "question": "A price of ₹1,000 is increased by 10% and then decreased by 10%. What is the final price?",
        "options": ["₹990", "₹1,000", "₹1,010", "₹1,100"],
        "answer": "₹990",
        "explanation": "₹1,000 × 1.10 × 0.90 = ₹990."
    },
    {
        "id": 50,
        "category": "Quantitative Aptitude",
        "difficulty": "Easy",
        "question": "How many minutes are there in 2.5 hours?",
        "options": ["120", "135", "150", "180"],
        "answer": "150",
        "explanation": "2.5 × 60 = 150 minutes."
    },
    {
        "id": 51,
        "category": "Logical Reasoning",
        "difficulty": "Easy",
        "question": "Find the next number: 3, 6, 9, 12, ?",
        "options": ["13", "14", "15", "18"],
        "answer": "15",
        "explanation": "Each term increases by 3."
    },
    {
        "id": 52,
        "category": "Logical Reasoning",
        "difficulty": "Easy",
        "question": "Which word does not belong?",
        "options": ["Rose", "Tulip", "Oak", "Lily"],
        "answer": "Oak",
        "explanation": "Oak is a tree; the others are flowers."
    },
    {
        "id": 53,
        "category": "Logical Reasoning",
        "difficulty": "Easy",
        "question": "If NORTH is written as HTRON in reverse order, how is EAST written in reverse order?",
        "options": ["TSAE", "ETSA", "SAET", "TASE"],
        "answer": "TSAE",
        "explanation": "Reversing the letters in EAST gives TSAE."
    },
    {
        "id": 54,
        "category": "Logical Reasoning",
        "difficulty": "Medium",
        "question": "Mira is older than Sam. Sam is older than Lee. Who is the youngest?",
        "options": ["Mira", "Sam", "Lee", "Cannot be determined"],
        "answer": "Lee",
        "explanation": "The order is Mira > Sam > Lee by age."
    },
    {
        "id": 55,
        "category": "Logical Reasoning",
        "difficulty": "Medium",
        "question": "Find the next letter: A, C, F, J, O, ?",
        "options": ["S", "T", "U", "V"],
        "answer": "U",
        "explanation": "The steps increase by one: +2, +3, +4, +5, then +6."
    },
    {
        "id": 56,
        "category": "Logical Reasoning",
        "difficulty": "Medium",
        "question": "All laptops are devices. All devices need power. Which conclusion follows?",
        "options": ["All laptops need power.", "All devices are laptops.", "Some laptops do not need power.", "No conclusion follows."],
        "answer": "All laptops need power.",
        "explanation": "Both statements together imply that laptops need power."
    },
    {
        "id": 57,
        "category": "Logical Reasoning",
        "difficulty": "Hard",
        "question": "A person walks 4 km north, then 3 km east. How far are they from the starting point?",
        "options": ["5 km", "6 km", "7 km", "8 km"],
        "answer": "5 km",
        "explanation": "The path forms a right triangle: √(4² + 3²) = 5 km."
    },
    {
        "id": 58,
        "category": "Logical Reasoning",
        "difficulty": "Hard",
        "question": "If 1 January is a Tuesday, what day is 15 January?",
        "options": ["Monday", "Tuesday", "Wednesday", "Thursday"],
        "answer": "Tuesday",
        "explanation": "The dates are 14 days apart, exactly two weeks."
    },
    {
        "id": 59,
        "category": "Logical Reasoning",
        "difficulty": "Hard",
        "question": "In a code, each number is doubled and then 1 is added. How is 7 coded?",
        "options": ["13", "14", "15", "16"],
        "answer": "15",
        "explanation": "7 × 2 + 1 = 15."
    },
    {
        "id": 60,
        "category": "Logical Reasoning",
        "difficulty": "Medium",
        "question": "Which number completes the pattern: 1, 4, 9, 16, ?",
        "options": ["20", "24", "25", "36"],
        "answer": "25",
        "explanation": "These are squares: 1², 2², 3², 4², followed by 5²."
    },
    {
        "id": 61,
        "category": "Verbal Ability",
        "difficulty": "Easy",
        "question": "Choose the antonym of 'Ancient'.",
        "options": ["Old", "Historic", "Modern", "Past"],
        "answer": "Modern",
        "explanation": "Modern is the opposite of ancient."
    },
    {
        "id": 62,
        "category": "Verbal Ability",
        "difficulty": "Easy",
        "question": "Choose the correctly spelled word.",
        "options": ["Separate", "Seperate", "Separete", "Sepparate"],
        "answer": "Separate",
        "explanation": "The correct spelling is separate."
    },
    {
        "id": 63,
        "category": "Verbal Ability",
        "difficulty": "Easy",
        "question": "Complete the sentence: They ___ to the library every Saturday.",
        "options": ["go", "goes", "going", "gone"],
        "answer": "go",
        "explanation": "The plural subject 'They' takes the base verb 'go'."
    },
    {
        "id": 64,
        "category": "Verbal Ability",
        "difficulty": "Medium",
        "question": "Choose the word closest in meaning to 'Reluctant'.",
        "options": ["Unwilling", "Eager", "Certain", "Cheerful"],
        "answer": "Unwilling",
        "explanation": "Reluctant means hesitant or unwilling."
    },
    {
        "id": 65,
        "category": "Verbal Ability",
        "difficulty": "Medium",
        "question": "Choose the correct word: Each of the applicants ___ a portfolio.",
        "options": ["have", "has", "are having", "were"],
        "answer": "has",
        "explanation": "The subject 'Each' is singular, so it takes 'has'."
    },
    {
        "id": 66,
        "category": "Verbal Ability",
        "difficulty": "Medium",
        "question": "What does 'once in a blue moon' mean?",
        "options": ["Very frequently", "At night", "Very rarely", "Unexpectedly"],
        "answer": "Very rarely",
        "explanation": "The idiom describes something that happens very infrequently."
    },
    {
        "id": 67,
        "category": "Verbal Ability",
        "difficulty": "Hard",
        "question": "Choose the sentence with correct subject-verb agreement.",
        "options": [
            "The list of items are on the desk.",
            "The list of items is on the desk.",
            "The list of items were on the desk.",
            "The list of items have been on the desk."
        ],
        "answer": "The list of items is on the desk.",
        "explanation": "The subject is the singular noun 'list', not the plural 'items'."
    },
    {
        "id": 68,
        "category": "Verbal Ability",
        "difficulty": "Hard",
        "question": "Choose the best transition: The first trial failed. ___, the team revised the design and tried again.",
        "options": ["However", "For example", "Similarly", "Meanwhile"],
        "answer": "However",
        "explanation": "However signals a contrast between failure and the team's response."
    },
    {
        "id": 69,
        "category": "Verbal Ability",
        "difficulty": "Hard",
        "question": "Which sentence uses 'their' correctly?",
        "options": [
            "Their going to the office.",
            "The team submitted their report.",
            "Put the book over their.",
            "Their is a new schedule."
        ],
        "answer": "The team submitted their report.",
        "explanation": "'Their' is a possessive determiner showing ownership of the report."
    },
    {
        "id": 70,
        "category": "Verbal Ability",
        "difficulty": "Medium",
        "question": "Choose the plural form of 'criterion'.",
        "options": ["Criterions", "Criteria", "Criterias", "Criterion"],
        "answer": "Criteria",
        "explanation": "The standard plural form of criterion is criteria."
    },
    {
        "id": 71,
        "category": "Data Interpretation",
        "difficulty": "Easy",
        "question": "A shop sold 12 red balls and 8 blue balls. How many balls were sold?",
        "options": ["18", "20", "22", "24"],
        "answer": "20",
        "explanation": "12 + 8 = 20 balls."
    },
    {
        "id": 72,
        "category": "Data Interpretation",
        "difficulty": "Easy",
        "question": "A class has 18 girls and 12 boys. How many students are in the class?",
        "options": ["28", "30", "32", "36"],
        "answer": "30",
        "explanation": "18 + 12 = 30 students."
    },
    {
        "id": 73,
        "category": "Data Interpretation",
        "difficulty": "Easy",
        "question": "A shop sold 15 notebooks in the morning and 9 in the afternoon. How many more were sold in the morning?",
        "options": ["4", "5", "6", "7"],
        "answer": "6",
        "explanation": "15 - 9 = 6 notebooks."
    },
    {
        "id": 74,
        "category": "Data Interpretation",
        "difficulty": "Medium",
        "question": "A company produced 120 units in Week 1 and 150 in Week 2. What was the percentage increase?",
        "options": ["20%", "25%", "30%", "35%"],
        "answer": "25%",
        "explanation": "The increase is 30; 30 / 120 × 100 = 25%."
    },
    {
        "id": 75,
        "category": "Data Interpretation",
        "difficulty": "Medium",
        "question": "A team scored 40, 50 and 60 points in three rounds. What was its average?",
        "options": ["45", "50", "55", "60"],
        "answer": "50",
        "explanation": "(40 + 50 + 60) / 3 = 50."
    },
    {
        "id": 76,
        "category": "Data Interpretation",
        "difficulty": "Medium",
        "question": "A shop's monthly sales were ₹20,000, ₹25,000 and ₹30,000. What was the total?",
        "options": ["₹70,000", "₹75,000", "₹80,000", "₹85,000"],
        "answer": "₹75,000",
        "explanation": "₹20,000 + ₹25,000 + ₹30,000 = ₹75,000."
    },
    {
        "id": 77,
        "category": "Data Interpretation",
        "difficulty": "Hard",
        "question": "A product's sales increased from 80 units to 100, then from 100 to 120. What was the total percentage increase from the start?",
        "options": ["40%", "45%", "50%", "60%"],
        "answer": "50%",
        "explanation": "The total increase is 40 units; 40 / 80 × 100 = 50%."
    },
    {
        "id": 78,
        "category": "Data Interpretation",
        "difficulty": "Hard",
        "question": "A survey has 500 responses. If 40% chose option A, how many responses chose another option?",
        "options": ["200", "250", "300", "350"],
        "answer": "300",
        "explanation": "60% chose another option; 0.60 × 500 = 300."
    },
    {
        "id": 79,
        "category": "Data Interpretation",
        "difficulty": "Hard",
        "question": "A store's sales were ₹24,000 on Monday and ₹36,000 on Tuesday. Tuesday sales were what percentage of Monday sales?",
        "options": ["125%", "140%", "150%", "160%"],
        "answer": "150%",
        "explanation": "36,000 / 24,000 × 100 = 150%."
    },
    {
        "id": 80,
        "category": "Data Interpretation",
        "difficulty": "Medium",
        "question": "A library lent 45 books on Monday and 55 on Tuesday. What was the average per day?",
        "options": ["45", "50", "55", "100"],
        "answer": "50",
        "explanation": "(45 + 55) / 2 = 50 books per day."
    }
]

QUESTIONS_PER_ATTEMPT = 10


class QuizSubmission(BaseModel):
    answers: dict[int, str]
    category: Optional[str] = None
    duration_seconds: int = Field(default=0, ge=0, le=900)


@router.get("/categories")
def get_categories():
    return {
        "categories": [
            "Quantitative Aptitude",
            "Logical Reasoning",
            "Verbal Ability",
            "Data Interpretation"
        ]
    }


@router.get("/questions")
def get_questions(
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    exclude_ids: Optional[str] = None,
):
    questions = QUESTION_BANK

    if category:
        questions = [
            q for q in questions
            if q["category"].lower() == category.lower()
        ]

    if not questions:
        raise HTTPException(status_code=404, detail="No questions found for this category.")

    excluded = set()
    if exclude_ids:
        try:
            excluded = {int(question_id) for question_id in exclude_ids.split(",") if question_id}
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="exclude_ids must be comma-separated question IDs.") from exc

    available_questions = [q for q in questions if q["id"] not in excluded]
    cycle_reset = len(available_questions) < QUESTIONS_PER_ATTEMPT
    if cycle_reset:
        available_questions = list(questions)

    preferred_questions = available_questions
    if difficulty:
        preferred_questions = [
            q for q in available_questions
            if q["difficulty"].lower() == difficulty.lower()
        ]

    if len(available_questions) < QUESTIONS_PER_ATTEMPT:
        raise HTTPException(
            status_code=400,
            detail=f"Not enough questions available. Each quiz needs {QUESTIONS_PER_ATTEMPT} questions."
        )

    preferred_ids = {q["id"] for q in preferred_questions}
    random.shuffle(preferred_questions)
    remaining_questions = [q for q in available_questions if q["id"] not in preferred_ids]
    random.shuffle(remaining_questions)
    selected_questions = (
        preferred_questions + remaining_questions
    )[:QUESTIONS_PER_ATTEMPT]

    # A difficulty preference is filled with other levels when needed.
    return {
        "total_questions": len(selected_questions),
        "difficulty_mixed": bool(difficulty and len(preferred_questions) < QUESTIONS_PER_ATTEMPT),
        "cycle_reset": cycle_reset,
        "questions": [
            {key: value for key, value in q.items()
             if key not in ("answer", "explanation")}
            for q in selected_questions
        ]
    }


@router.post("/submit")
def submit_quiz(submission: QuizSubmission, user_id: str = Depends(require_user_id)):
    question_lookup = {q["id"]: q for q in QUESTION_BANK}

    if not submission.answers:
        raise HTTPException(
            status_code=400,
            detail="Please submit at least one answer."
        )

    if len(submission.answers) != QUESTIONS_PER_ATTEMPT:
        raise HTTPException(
            status_code=400,
            detail=f"Each quiz attempt must include exactly {QUESTIONS_PER_ATTEMPT} answers."
        )

    invalid_ids = [
        question_id for question_id in submission.answers
        if question_id not in question_lookup
    ]

    if invalid_ids:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid question IDs: {invalid_ids}"
        )

    submitted_questions = [question_lookup[question_id] for question_id in submission.answers]
    categories = {question["category"] for question in submitted_questions}
    if len(categories) != 1 or (
        submission.category and submission.category not in categories
    ):
        raise HTTPException(
            status_code=400,
            detail="All submitted questions must belong to the selected category."
        )

    results = []
    score = 0

    for question_id, user_answer in submission.answers.items():
        question = question_lookup[question_id]
        is_correct = (
            user_answer.strip().lower()
            == question["answer"].strip().lower()
        )

        if is_correct:
            score += 1

        results.append({
            "question_id": question_id,
            "your_answer": user_answer,
            "correct_answer": question["answer"],
            "is_correct": is_correct,
            "explanation": question["explanation"]
        })

    total = len(submission.answers)
    category = submitted_questions[0]["category"]
    record_quiz_attempt(
        user_id=user_id,
        category=category,
        score=score,
        total_questions=total,
        duration_seconds=submission.duration_seconds,
        questions_answered=sum(
            bool(answer.strip()) for answer in submission.answers.values()
        ),
    )

    return {
        "score": score,
        "total_questions": total,
        "percentage": round((score / total) * 100, 2),
        "results": results
    }
