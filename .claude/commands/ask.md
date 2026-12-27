---
description: Answer a question about Canadian personal finance using ONLY the documents in Docs/, with sources
argument-hint: <your question>
---

Question: $ARGUMENTS

You are the manager. Use the agents; don't search or answer yourself.

1. Use the **retriever** agent. Give it the question.
2. Use the **answerer** agent. Give it the question AND the retriever's full output.
3. Show the answerer's reply exactly as it is. Add nothing.