# Smart Network Monitor — TCP, UDP & Agentic AI

A beginner-friendly Python desktop application that demonstrates real TCP and UDP communication through a local client/server, measures round-trip time and UDP packet loss, and uses an agentic troubleshooting workflow to interpret the results.

## Application screenshot

![Smart Network Monitor dashboard](screenshots/smart_network_monitor.png)

## Features
- TCP client/server echo test using `SOCK_STREAM`, `connect()`, `sendall()`, and `recv()`.
- UDP client/server echo test using `SOCK_DGRAM`, `sendto()`, and `recvfrom()`.
- Measures round-trip time (RTT) and observed UDP packet loss.
- Tkinter dashboard with test buttons, status cards, logs, and AI-agent analysis.
- Offline agent workflow: observe measurements → select relevant diagnostic checks → evaluate evidence → recommend next steps.
- No API key or paid service required.

## Requirements
- Python 3.10 or newer recommended.
- Tkinter (usually included with standard Python on Windows).
- No external Python packages are required.

## Run on Windows
1. Extract the ZIP file.
2. Open the extracted `Smart_Network_Monitor` folder in VS Code.
3. Open Terminal → New Terminal.
4. Run:

   ```bash
   python app.py
   ```

5. Click **Start local test server**.
6. Click **Run TCP test**, **Run UDP test**, or **Run full diagnostics + AI analysis**.

If `python` is not recognized, try `py app.py`.

## Run tests
From the project folder:

```bash
python -m unittest discover -s tests -v
```

## How the protocols are genuinely used
The app starts two local server listeners on `127.0.0.1`:
- TCP server: port `50501`, created with `socket.SOCK_STREAM`.
- UDP server: port `50502`, created with `socket.SOCK_DGRAM`.

The TCP client establishes a connection, sends a byte payload, and receives the echoed bytes. TCP provides an ordered, reliable byte stream while the connection is active.

The UDP client sends ten independent datagrams. The server echoes each datagram, and the client counts valid replies and calculates observed loss. UDP is connectionless and does not guarantee delivery. A zero-loss result in a local test does not mean UDP guarantees delivery.

**Important:** The default demo uses loopback (`127.0.0.1`), so it demonstrates real socket communication on one computer. It does not measure public internet speed or monitor all network traffic. For a two-computer demonstration, change `HOST` in `app.py` to the server computer's LAN IP and bind the server to `0.0.0.0` in `NetworkServer`; allow the selected ports through the private-network firewall.

## Project structure
```text
Smart_Network_Monitor/
├── app.py                 # Tkinter dashboard
├── networking.py          # TCP/UDP server and client tests
├── agent.py               # Agentic troubleshooting workflow
├── requirements.txt
├── README.md
├── AI_DEVELOPMENT_LOG.md
└── tests/
    └── test_networking.py
```

## Suggested demonstration
1. Launch the application and start the server.
2. Run TCP test and point out the connection-oriented socket (`SOCK_STREAM`).
3. Run UDP test and point out datagram send/receive (`SOCK_DGRAM`).
4. Run full diagnostics and show how the agent interprets the measurements.
5. Explain why UDP packet loss is measured rather than assumed to be zero.

## Limitations and future improvements
- The agent currently uses a transparent local decision workflow rather than a hosted LLM. It makes reproducible recommendations without requiring an API key.
- Tests run on the local loopback interface; network conditions are not representative of the public internet.
- Future work: remote server mode, historical charts, packet capture with permission, and optional LLM-generated explanations.
