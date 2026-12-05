# TCP analysis script
# How to run: python3 tcp_analysis.py
# Ensure you have the required libraries installed: scapy, matplotlib
# The file "tcp-capture.pcapng" should be in the "data" folder.

from pathlib import Path
from collections import defaultdict
from scapy.all import rdpcap, IP, TCP
import matplotlib.pyplot as plt

capture_path = "tcp-capture.pcapng"
output_dir = "output/tcp"

packets = rdpcap(capture_path)

out = Path(output_dir)
out.mkdir(parents=True, exist_ok=True)


# IP addresses and ports of the TCP connection
client_ip, client_port = "10.0.2.15", 40150
server_ip, server_port = "128.119.245.12", 80

flow = (client_ip, server_ip, client_port, server_port)
reverse_flow = (server_ip, client_ip, server_port, client_port)


# ================================================== #
# LOAD AND SEPARATE TCP PACKETS
# ================================================== #


data_packets = []   # Data segments sent by the client
ack_packets = []    # ACKs sent by the server

# Iterate over the packets and separate data segments and ACKs
for p in packets:
    if TCP not in p:
        continue
    src = p[IP].src
    dst = p[IP].dst
    tcp = p[TCP]

    # Data segments sent by the client
    if (src, dst, tcp.sport, tcp.dport) == flow:
        size = len(bytes(tcp.payload))
        if size > 0:    # Only consider segments with payload
            data_packets.append((float(p.time), tcp.seq, size))

    # ACKs sent by the server
    elif (src, dst, tcp.sport, tcp.dport) == reverse_flow:
        # TCP flags:
        # FIN = 0x01
        # SYN = 0x02
        # RST = 0x04
        # PSH = 0x08
        # ACK = 0x10
        # URG = 0x20
        # ECE = 0x40
        # CWR = 0x80
        if tcp.flags & 0x10:  # Check if the ACK flag is set
            ack_packets.append((float(p.time), tcp.ack))

# Sort by time
data_packets.sort()
ack_packets.sort()

# Time of the first data segment
t0 = data_packets[0][0]


# ================================================== #
# FIGURES
# ================================================== #


# 1. TCP sequence number versus time (Stevens plot)
base_seq = data_packets[0][1]   # The sequence number of the first data segment, used as the reference for relative sequence numbers

times = [t - t0 for t, _, _ in data_packets]
seqs = [seq - base_seq for _, seq, _ in data_packets]

plt.figure(figsize=(10, 5))
plt.scatter(times, seqs, s=12, alpha=0.7)
plt.xlabel("Time (s)")
plt.ylabel("Relative sequence number (bytes)")
plt.title("TCP Sequence Number vs. Time")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(out / "tcp_stevens.pdf")
plt.close()


# 2. TCP RTT and EstimatedRTT
# Keep only the first transmission of each sequence number
# This avoids using retransmitted segments as RTT samples
segments = []
seen_seq = set()

for t, seq, size in data_packets:
    if seq not in seen_seq:
        seq_start = seq - base_seq
        seq_end = seq_start + size
        segments.append((seq_start, seq_end, t))
        seen_seq.add(seq)

# Sort by starting sequence number
segments.sort()

samples = []    # List of (time, RTT) samples
last_ack = 0    # Tracks the last ack sequence number to avoid counting duplicate ACKs

for ack_time, ack in ack_packets:
    ack_rel = ack - base_seq

    # Only process ACKs that acknowledge new data
    if ack_rel > last_ack:
        # Find the first segment newly acknowledged by this ACK
        candidates = []
        for seq, end, sent_time in segments:
            if last_ack < end <= ack_rel:
                candidates.append((seq, end, sent_time))

        if candidates:
            seq, end, sent_time = candidates[0]
            samples.append((ack_time - t0, ack_time - sent_time))

        last_ack = ack_rel

sample_times = [t for t, _ in samples]      # Times of the RTT samples (relative to the first data segment)
rtts = [rtt * 1000 for _, rtt in samples]   # RTT samples in milliseconds

# Calculate EstimatedRTT
alpha = 0.125
estimated = [rtts[0]]

for rtt in rtts[1:]:
    next_estimate = (1 - alpha) * estimated[-1] + alpha * rtt
    estimated.append(next_estimate)

plt.figure(figsize=(10, 5))
plt.scatter(sample_times, rtts, s=18, label="Measured RTT")
plt.plot(
    sample_times,
    estimated,
    linewidth=1,
    label="EstimatedRTT (alpha = 0.125)",
    color="red"
)
plt.xlabel("Time (s)")
plt.ylabel("RTT (ms)")
plt.title("TCP RTT and EstimatedRTT")
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig(out / "tcp_rtt.pdf")
plt.close()


# 3. TCP throughput in 50 ms intervals.
# Count the TCP payload bytes sent in each interval.
interval = 0.05
byte_counts = defaultdict(int)

for t, _, size in data_packets:
    bucket = int((t - t0) / interval)
    byte_counts[bucket] += size

last_bucket = max(byte_counts)

times = []
throughput = []

for bucket in range(last_bucket + 1):
    times.append((bucket + 0.5) * interval)
    throughput.append(byte_counts[bucket] / interval)

plt.figure(figsize=(10, 5))
plt.plot(times, throughput, marker=".", linewidth=1.5)
plt.xlabel("Time (s)")
plt.ylabel("Throughput (bytes/s)")
plt.title("TCP Throughput (50 ms intervals)")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(out / "tcp_throughput.pdf")
plt.close()

print(f"TCP graphs saved to: {out.resolve()}")


# Print additional TCP results

print("\nTCP handshake:")

syn_packet = next(
    p for p in packets
    if TCP in p and (p[TCP].flags & 0x02)
    and not (p[TCP].flags & 0x10)
)

syn_ack_packet = next(
    p for p in packets
    if TCP in p and (p[TCP].flags & 0x12) == 0x12
    and p[IP].src == server_ip
    and p[IP].dst == client_ip
)

print(f"SYN sequence number: {syn_packet[TCP].seq}")
print(f"SYN-ACK sequence number: {syn_ack_packet[TCP].seq}")
print(f"SYN-ACK acknowledgment number: {syn_ack_packet[TCP].ack}")
print(f"Expected SYN-ACK acknowledgment: {syn_packet[TCP].seq + 1}")

# Find repeated sequence numbers among data segments.
sequence_numbers = [seq for _, seq, _ in data_packets]
repeated_sequences = len(sequence_numbers) - len(set(sequence_numbers))

print(f"\nData segments: {len(data_packets)}")
print(f"Repeated data sequence numbers: {repeated_sequences}")
