# Test Data Management

Good test data is realistic, isolated per test run, and easy to reset.
Shared test environments with hand-edited data tend to rot: tests start
depending on incidental state left behind by other tests, and failures
become hard to reproduce.

Common approaches: seed a fresh database per test run from fixtures,
generate synthetic data programmatically (including edge cases like
empty strings, unicode, and boundary values), and tear down created data
after each test rather than relying on manual cleanup.

Synthetic data generation is also useful for privacy -- it avoids copying
real customer data into lower environments.
