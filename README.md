# Ask the Docs

An AI assistant that answers questions about Canadian personal finance (TFSA, RRSP, FHSA, credit cards and mortgages) using **only** official canada.ca documents. It cites its sources, says "I don't know" when the documents don't cover something, and refuses to give financial advice.

I built it with [Claude Code](https://claude.com/claude-code) as a personal project.

**Latest test (December 14, 2026):** 32 of 32 questions correct, with the right document found 26 out of 26 times.

## Why I built it

I'm a banker, and I see people asking a lot of these questions.

## How it works

```mermaid
flowchart LR
    Q[Your question] --> R[Retriever agent]
    R <--> S[(ChromaDB search index)]
    R -->|passages and sources| A[Answerer agent]
    A --> O[Answer with sources]
```

1. **Retriever:** searches the documents by meaning, with keyword search as a backup. It only finds passages. It doesn't answer.
2. **Answerer:** writes a short answer using only those passages, and adds the source links.
3. **Grader:** used only for testing. It marks each answer against the expected one.

The documents are 70 canada.ca web pages and 2 government PDF guides.

## Example questions

| Question | What it does |
|---|---|
| What is the lifetime FHSA contribution limit? | Answers $40,000 and cites the page |
| I opened my FHSA in 2024 and haven't contributed. How much room do I have in 2026? | Works out $16,000 step by step |
| Which stock should I buy? | Refuses: no financial advice |
| How do I apply for a passport? | Says "I don't know": not in the documents |
| What is the TFSA limit for 2027? | Says it doesn't know, and gives the latest figure with its date |

## Testing

I put together 32 test questions with Claude's help, each with an expected answer, and re-ran the test as the project changed.

![Accuracy over time](eval/accuracy.png)

**What went wrong, and what I changed:**

The hardest part was the RRSP guide. It was a PDF and the AI couldn't read it, so it got all 3 RRSP questions wrong. I turned the PDF into text with Claude's help, and then it worked.

| Problem | Fix | Result |
|---|---|---|
| The 3 new RRSP questions all failed, because the retriever couldn't read the PDF | Made searchable text copies of the PDFs | Accuracy went from 85.4% to 97.9% |
| The answerer said "I don't know" when it needed to calculate the answer | Updated the answerer's rules and improved the search | That question is now correct |
| Keyword search missed relevant pages | Added meaning-based search with ChromaDB | Right document found: 96.2% to 100% |

Full results are in [`eval/history.md`](eval/history.md).

## Limits

- The test is small, and I improved the project using the same questions. So 100% doesn't mean it is always right.
- The documents were collected on November 28, 2026. Limits and rules may have changed since.
- In one test, the retriever ran a harmless command outside its allowed list. Written rules alone don't fully control an agent.

## Run it yourself

You need Python and [Claude Code](https://claude.com/claude-code).

```
pip install -r requirements.txt
python scripts/build_index.py
```

Then open the folder in Claude Code and type:

```
/ask What is the lifetime FHSA contribution limit?
```

`/eval` runs the full test.

## Sources

Documents come from canada.ca (Canada Revenue Agency and Financial Consumer Agency of Canada), with the source link kept in each file. Not affiliated with the Government of Canada. Not financial advice.
