# Agentic AI Development Log

## Project
Smart Network Monitor — a desktop tool that demonstrates TCP and UDP communication and diagnoses test outcomes.

## How Agentic AI was used
An AI development partner was used to:
1. Translate the assignment requirements into a feasible project scope.
2. Design a client/server architecture with separate TCP and UDP sockets.
3. Generate and organize the Python modules and user interface.
4. Review the protocol implementation and identify edge cases such as timeouts and UDP packet loss.
5. Create repeatable tests and user-facing documentation.
6. Explain the code and prepare a demonstration sequence.

## Agent inside the application
The application includes a small troubleshooting agent in `agent.py`. Its workflow is:
- **Observe:** read TCP success/failure, round-trip time, UDP replies, and observed packet loss.
- **Plan:** choose the relevant diagnostic branch based on the observed protocol results.
- **Act:** run the selected TCP and UDP diagnostic tools when the user requests full diagnostics.
- **Evaluate:** compare successful and failed tests.
- **Recommend:** return targeted next steps and an overall status.

This is a transparent, deterministic agentic workflow. It is deliberately offline and does not pretend that a rule-based decision engine is a generative LLM. The AI development partner supported project planning, implementation, debugging review, and documentation.

## Validation plan
- TCP: confirm that the received payload exactly matches the sent payload.
- UDP: send numbered datagrams, count valid echoes, and calculate observed packet loss.
- Failure path: stop the server or use a wrong port and confirm the client reports an error/timeout.
- Repeatability: run the unit tests with `python -m unittest discover -s tests -v`.

## What was learned
- TCP uses a connection-oriented reliable byte stream.
- UDP sends independent datagrams and does not guarantee delivery.
- RTT is measured with a monotonic high-resolution timer.
- A local loopback demonstration validates socket communication but does not represent internet-wide performance.
