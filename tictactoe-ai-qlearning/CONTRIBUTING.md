# Contributing to Tic-Tac-Toe AI

Thanks for taking the time to contribute! 🎉

## How to contribute

1. **Fork** the repository
2. **Clone** your fork locally
3. Create a **feature branch**: `git checkout -b feat/my-feature`
4. Make your changes and add tests when applicable
5. Run the test suite: `python -m pytest tests/ -v`
6. **Commit** with a clear message (see below)
7. **Push** to your fork and open a **Pull Request**

## Commit message convention

We loosely follow [Conventional Commits](https://www.conventionalcommits.org):

```
feat:     new feature
fix:      bug fix
docs:     documentation only
style:    formatting, white-space, …
refactor: code change that neither fixes a bug nor adds a feature
test:     adding or updating tests
chore:    build / tooling / dependencies
perf:     performance improvements
```

Examples:
- `feat(agent): add DQN baseline`
- `fix(api): validate action range in /move endpoint`
- `docs: clarify training command in README`

## Code style

- **Python**: PEP-8, 4-space indent, type hints encouraged
- **JavaScript**: 4-space indent, single quotes, semicolons
- **HTML / CSS**: 4-space indent

## Reporting bugs

Open an issue with:
1. A clear title
2. Steps to reproduce
3. Expected vs actual behaviour
4. Environment (OS, Python version, browser if frontend)

## Questions

Feel free to open a **Discussion** or an issue with the `question` label.
