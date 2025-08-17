# The Test Pyramid

The test pyramid is a model for balancing test types by speed and cost:
a large base of fast, cheap unit tests, a smaller middle layer of
integration tests, and a small top layer of slow, expensive end-to-end
(E2E) UI tests.

The goal is to catch most bugs cheaply at the unit level, and reserve E2E
tests for verifying that the fully assembled system works from a user's
perspective -- not for exhaustively testing business logic, which belongs
in unit tests.

An "ice cream cone" anti-pattern -- mostly E2E tests, few unit tests --
leads to slow, brittle suites that are expensive to maintain and slow to
give feedback.
