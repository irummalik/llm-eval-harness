# Regression Testing

Regression testing verifies that previously working functionality still
works after a code change. It's typically automated, since manually
re-checking everything on every change doesn't scale.

A regression suite is usually built from tests written for past bugs
(so the same bug can't silently come back), plus core user-flow coverage.
Running the regression suite in CI on every pull request catches
regressions before they reach production, rather than after a customer
reports them.

Regression testing applies beyond UI/functional tests too -- performance
regression testing and, increasingly, LLM output regression testing
(catching when a prompt or model change silently degrades output quality)
follow the same principle: compare current behavior against a known-good
baseline and flag drift.
