"""A small agentic troubleshooting workflow.

The agent observes measured results, selects follow-up checks, evaluates evidence,
and produces actionable recommendations. It works offline and needs no API key.
An optional LLM integration can be added later without changing the network layer.
"""

class NetworkTroubleshootingAgent:
    def analyze(self, results):
        tcp = results.get("tcp", {})
        udp = results.get("udp", {})
        actions = []
        findings = []

        # Observe: inspect the evidence collected by TCP/UDP tools.
        if tcp.get("ok"):
            findings.append(f'TCP completed successfully in {tcp["rtt_ms"]:.2f} ms.')
        else:
            findings.append(f'TCP test failed: {tcp.get("error", "no response")}.')
            actions.append("Check that the TCP server is running and that the selected TCP port is not blocked.")

        if udp.get("received", 0) > 0:
            loss = udp.get("packet_loss_percent", 100)
            findings.append(
                f'UDP received {udp["received"]}/{udp["sent"]} datagrams '
                f'({loss:.0f}% observed loss).'
            )
            if loss > 0:
                actions.append("Repeat the UDP test; datagrams can be lost because UDP does not guarantee delivery.")
            else:
                actions.append("UDP echo test passed with no observed packet loss in this small local sample.")
        else:
            findings.append("UDP received no valid replies.")
            actions.append("Check the UDP listener, destination port, and firewall settings.")

        # Plan / tool selection: decide whether to compare both protocol outcomes.
        if tcp.get("ok") and udp.get("received", 0) > 0:
            actions.append("Compare TCP and UDP results over several runs; this local loopback test measures protocol behavior, not internet speed.")
            status = "Healthy"
        elif tcp.get("ok") or udp.get("received", 0) > 0:
            actions.append("One protocol test passed and one failed; investigate the failed listener separately.")
            status = "Needs attention"
        else:
            status = "Offline / test failure"
            actions.append("Start the local test server and run the diagnostics again.")

        summary = "AGENT ANALYSIS\n\n" + "\n".join(f"• {item}" for item in findings)
        return {"status": status, "summary": summary, "actions": actions}
