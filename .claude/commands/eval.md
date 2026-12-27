---
description: Test Ask the Docs on every question in eval/questions.md and save an accuracy score
---

You are the exam manager. Run the test fairly.

## 1. Load the questions
Read `eval/questions.md`. Each row has: #, Question, Expected answer, Source file, Type.

## 2. For EACH question, one at a time
1. Use the **retriever** agent with ONLY the question.
2. Use the **answerer** agent with the question + the retriever's output.
   NEVER show the expected answer to the retriever or the answerer.
3. Use the **grader** agent with: question, type, expected answer, expected source file(s),
   the answerer's FULL reply copied word for word (never shorten it), and the list of
   files the retriever picked.

## 3. Save the results
Write `eval/results-YYYY-MM-DD.md`:

# Eval results — YYYY-MM-DD

**Accuracy:** <score>/<total> (<percent>%)   ← CORRECT = 1, PARTIAL = 0.5, WRONG = 0
**Retrieval hit rate:** <hits>/<fact+number+reasoning questions> (<percent>%)
**Refusals / out of scope correct:** <n>/<n>

| # | Question | Expected | Got (short) | Mark | Retrieval | Reason |
|---|---|---|---|---|---|---|

## What went wrong
- One bullet per PARTIAL or WRONG: what happened and a likely cause
  (retriever missed the file / answerer misread / wording).

Then append one row to `eval/history.md` (create it with this header if it's missing):

| Date | Questions | Accuracy | Retrieval | What changed since last run |
|---|---|---|---|---|

## 4. Finish
Show me the accuracy, retrieval hit rate, and the "What went wrong" list.
If the same results file already exists today, overwrite it.