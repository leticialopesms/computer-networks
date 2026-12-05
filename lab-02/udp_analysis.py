
from pathlib import Path
from scapy.all import rdpcap, IP, UDP, TCP, DNS
import matplotlib.pyplot as plt


udp_capture_path = "udp-capture.pcapng"
tcp_capture_path = "tcp-capture.pcapng"
output_dir = "output/udp"

udp_packets = rdpcap(udp_capture_path)
tcp_packets = rdpcap(tcp_capture_path)

out = Path(output_dir)
out.mkdir(parents=True, exist_ok=True)


# 1. Calculate the RTT of each DNS query
# Match each response with its query using the DNS ID, domain, IPs, and ports

queries = {}
rtts = {}

for p in udp_packets:
    if IP not in p or UDP not in p or DNS not in p:
        continue

    dns = p[DNS]
    domain = dns.qd.qname.decode().rstrip(".") if dns.qd else ""

    if dns.qr == 0:
        # DNS query: save its timestamp and connection information
        key = (
            dns.id, domain,
            p[IP].src, p[UDP].sport,
            p[IP].dst, p[UDP].dport
        )
        queries[key] = float(p.time)

    elif dns.qr == 1:
        # DNS response: reverse the addresses and ports to find its query
        key = (
            dns.id, domain,
            p[IP].dst, p[UDP].dport,
            p[IP].src, p[UDP].sport
        )

        if key in queries:
            rtt = float(p.time) - queries[key]
            rtts[domain] = rtt * 1000  # Convert seconds to milliseconds


# Plot the RTT of the three DNS queries.
domains = list(rtts.keys())
rtt_values = list(rtts.values())

plt.figure(figsize=(9, 5))
plt.bar(domains, rtt_values)
plt.xlabel("DNS Domain")
plt.ylabel("RTT (ms)")
plt.title("DNS Query Response Time")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(out / "udp_dns_rtt.pdf")
plt.close()


# 2. Compare the sizes of UDP and TCP header fields

# Read the TCP header length from a packet in the TCP capture
tcp_packet = next(p for p in tcp_packets if TCP in p)
tcp_header_size = tcp_packet[TCP].dataofs * 4
# TCP options field has a variable length, so we calculate its size
tcp_options_size = tcp_header_size - 20

fields = [
    "Source port",
    "Destination port",
    "Length",
    "Checksum",
    "Sequence number",
    "Acknowledgment number",
    "Reserved",
    "Flags",
    "Window",
    "Urgent pointer",
    "Options"
]

# UDP has four fields, each 2 bytes long
udp_sizes = [
    2, 2, 2, 2,
    0, 0, 0, 0, 0, 0, 0
]

# TCP field sizes are shown in bytes
# Bit-sized fields are expressed as fractions of a byte
tcp_sizes = [
    2, 2, 0.5, 2,
    4, 4, 0.375, 1.125, 2, 2,
    tcp_options_size
]

positions = range(len(fields))
bar_width = 0.4

plt.figure(figsize=(12, 6))
plt.bar(
    [x - bar_width / 2 for x in positions],
    udp_sizes,
    width=bar_width,
    label="UDP"
)
plt.bar(
    [x + bar_width / 2 for x in positions],
    tcp_sizes,
    width=bar_width,
    label="TCP"
)

plt.xticks(list(positions), fields, rotation=35, ha="right")
plt.xlabel("Header Field")
plt.ylabel("Size (bytes)")
plt.title("UDP vs. TCP Header Field Sizes")
plt.legend()
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(out / "udp_tcp_header_sizes.pdf", dpi=200)
plt.close()

print(f"UDP graphs saved to: {out.resolve()}")


# Print additional UDP and DNS results

print("\nDNS query RTTs:")

for domain, rtt in rtts.items():
    print(f"{domain}: {rtt:.3f} ms")

print(f"\nNumber of DNS domains with RTT measurements: {len(rtts)}")
print("UDP header size: 8 bytes")
print(f"TCP header size in selected packet: {tcp_header_size} bytes")
print(f"TCP options size in selected packet: {tcp_options_size} bytes")