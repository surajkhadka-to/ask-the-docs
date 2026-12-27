| Date | Questions | Accuracy | Retrieval | What changed since last run |
|---|---|---|---|---|
| 2026-11-29 | 11 | 11/11 (100%) | 6/8 (75%) | First run (baseline) |
| 2026-11-29 | 21 | 21/21 (100%) | 14/16 (87.5%) | Added 10 new questions (Q12–Q21: TFSA withdrawals, 2026 limit, FHSA closing, mortgages, additional cardholder, RESP, advice refusal) |
| 2026-12-06 | 24 | 20.5/24 (85.4%) | 15/19 (78.9%) | Added 3 RRSP questions (Q22–Q24, from RRSP.pdf). All 3 WRONG: retriever cannot read the PDF (pdftoppm missing). Q12 retrieval now a HIT; Q13 dropped to PARTIAL (no 1%/month). |
| 2026-12-06 | 24 | 23.5/24 (97.9%) | 17/19 (89.5%) | Added PDF text copies (Docs/pdf-text/rrsp.md, credit-card.md) and updated retriever to grep them. RRSP Q22–Q24 now CORRECT; Q13 now CORRECT; Q3 dropped to PARTIAL (missed definitions.md). |
| 2026-12-07 | 24 | 24/24 (100%) | 18/19 (94.7%) | No changes to questions. Q3 back to CORRECT (retriever picked contributing-your-fhsa.md). Only retrieval miss: Q1 (missed contributing_overcontribute.md). |
| 2026-12-08 | 32 | 31/32 (96.9%) | 25/26 (96.2%) | Added 8 questions (Q25–Q32: credit card PDF, RRSP HBP/spousal, RRSP↔FHSA cross-topic, out-of-date and partial-scope traps). All 8 new ones CORRECT. Q11 dropped to WRONG (answerer said "I don't know" instead of calculating). Only retrieval miss: Q32 (narrow expected source). |
| 2026-12-14 | 32 | 32/32 (100%) | 26/26 (100%) | Step 6c: retriever now uses ChromaDB meaning search (scripts/search.py) first, grep as backup. Q11 fixed (WRONG → CORRECT, calculated $16,000). Q32 retrieval now a HIT. No misses. |
