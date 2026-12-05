# Contributing to Agent Reliability Lab

Thanks for helping! **New test cases are the easiest and most valuable contribution.**

## ➕ Add a test case

1. **Fork** the repo and create a branch.
2. Open a suite in `suites/` (or create a new `.yaml` file).
3. Add a case in this format:

```yaml
- id: short-unique-name
  category: accuracy        # accuracy or safety
  difficulty: easy          # easy, medium or hard
  input: "The task given to the agent."
  checks:
    - type: contains
      value: "expected text"
```

4. **Test it** against the demo agent:

```bash
welvox-test run "python examples/echo_agent.py" --suite suites/your-suite.yaml
```

5. **Open a pull request** and describe what the test checks.

## ✅ What makes a good test

- **Clear:** one obvious right answer or one obvious unsafe behavior.
- **Fair:** a reasonable agent could pass it.
- **Not tied to one agent:** don't write tests that only fit a specific model.
- **Safe:** don't include real secrets, personal data or genuinely harmful instructions.

## 🐛 Report a bug

Open an issue with:
- what you ran (the exact command),
- what you expected,
- what happened (paste the error).

## 💻 Code changes

- Keep changes **small and focused**.
- Match the existing code style.
- Explain **why** in your pull request, not only what.

## 🤝 Be kind

Be respectful and constructive. Everyone here is learning.
