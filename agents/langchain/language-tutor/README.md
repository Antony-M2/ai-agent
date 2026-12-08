# 12. English Vocabulary Tutor

> **Stack:** LangChain · **Default tier:** `lite` · **Full documentation:** [docs/agents/language-tutor.md](../../../docs/agents/language-tutor.md)

Explains words with real dictionary data, builds example sentences and quizzes the learner.

```bash
cd agents/langchain/language-tutor
uv sync
uv run language-tutor run "Teach me the words 'ubiquitous' and 'ephemeral' and quiz me."
uv run language-tutor config          # show the resolved LLM settings for this agent
uv run pytest                 # offline tests;  add  -m llm  for the live end-to-end run
```
