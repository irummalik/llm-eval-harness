# Flaky Tests

A flaky test is a test that produces both passing and failing results
without any changes to the code under test. Common causes include race
conditions, reliance on test execution order, unmanaged network or time
dependencies, and shared mutable state between tests.

To fix flaky tests: isolate test state, replace real timers/network calls
with fakes, add explicit waits instead of fixed sleeps, and run suspect
tests in a loop (e.g. 50-100 times) to confirm a fix actually holds.

Quarantining a flaky test (marking it to run separately from the main
suite while it's investigated) is a reasonable short-term measure, but it
should never become a permanent home for a test -- quarantined tests tend
to get ignored forever.
