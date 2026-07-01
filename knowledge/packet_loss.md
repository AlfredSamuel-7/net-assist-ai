# Troubleshooting Packet Loss and High Latency

Packet loss occurs when data packets traveling across a network fail to reach their destination. High latency (lag) is the time it takes for data to travel from its source to its destination. Both degrade network performance, especially for real-time applications like VoIP, gaming, and video conferencing.

## Symptoms of Packet Loss and Latency
* Choppy audio or freezing video during calls.
* Website pages failing to load completely (e.g., missing images, styling).
* High ping times (latencies over 150ms) or "Request timed out" messages in ping tests.

## Step-by-Step Troubleshooting

### 1. Perform a Ping Test
Test connectivity to local and external addresses to isolate the problem.
* **Ping the Local Router (Default Gateway):**
  Find your default gateway (usually `192.168.1.1` or `192.168.0.1`) and ping it:
  ```bash
  ping -t 192.168.1.1
  ```
  If there is packet loss here, the issue is on your local network (e.g., weak Wi-Fi signal, bad ethernet cable).
* **Ping an External Server:**
  ```bash
  ping -t 8.8.8.8
  ```
  If local ping is clean but external ping shows packet loss, the issue lies with your ISP or the external path.

### 2. Identify Latency Bottlenecks with traceroute / tracert
Use `traceroute` (macOS/Linux) or `tracert` (Windows) to see where the latency or packet loss begins.
```bash
# On Windows
tracert 8.8.8.8

# On macOS/Linux
traceroute 8.8.8.8
```
Observe the response times (in milliseconds) at each hop.
* If a sudden spike in latency or packet loss (represented by asterisks `*`) occurs at the first hop, the issue is local.
* If it occurs several hops down, it's an ISP routing or backbone networking issue.

### 3. Check Physical Connections and Wi-Fi Signal
* **Ethernet vs. Wi-Fi:** Wireless networks are prone to radio interference, wall obstacles, and congestion. If possible, switch to a wired Ethernet cable to verify if the issue resolves.
* **Cable Health:** Damaged or bent Ethernet cables (Cat5, Cat5e, Cat6) can cause signal degradation. Swap out cables to test.
* **Wi-Fi Channel Congestion:** If you must use Wi-Fi, change your router's wireless channel to one that is less congested (using a Wi-Fi analyzer app).

### 4. Limit Bandwidth-Heavy Tasks
High packet loss can occur due to network congestion (bufferbloat). Check if other devices or applications are performing:
* Large file downloads or uploads.
* 4K/8K video streaming.
* BitTorrent downloads.
Apply Quality of Service (QoS) rules in the router settings to prioritize voice/real-time packets.
