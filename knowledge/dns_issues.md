# Troubleshooting DNS Resolution Issues

Domain Name System (DNS) issues are one of the most common causes of network connectivity problems. When DNS fails, users cannot access websites or services using domain names (like `google.com`), even if direct IP connection (like pinging `8.8.8.8`) still works.

## Symptoms of DNS Issues
* "Server Not Found" or "DNS_PROBE_FINISHED_NXDOMAIN" errors in web browsers.
* Ability to ping IP addresses (e.g., `ping 8.8.8.8`) but not domain names (e.g., `ping google.com`).
* Slow loading times when initially navigating to a website, but normal speed once connected.

## Step-by-Step Troubleshooting

### 1. Check Network Connectivity
Ensure you actually have an active network connection before troubleshooting DNS.
```bash
ping 8.8.8.8
```
If this ping fails, the issue is general network connectivity (Wi-Fi, Ethernet, or Router), not DNS.

### 2. Verify DNS Settings using nslookup
Use the `nslookup` utility to query a domain and see which DNS server is responding.
```bash
nslookup google.com
```
* **Expected Output:** Returns the IP addresses of the queried domain and shows the DNS server that resolved it.
* **Error Output:** If it returns `DNS request timed out` or `Server failed`, your configured DNS server is unresponsive or unreachable.

### 3. Flush the DNS Cache
Sometimes local DNS caches store stale or corrupt records. Flushing the cache clears this database.
* **On Windows:**
  Open Command Prompt as administrator and run:
  ```cmd
  ipconfig /flushdns
  ```
* **On macOS:**
  Open Terminal and run:
  ```bash
  sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder
  ```
* **On Linux (systemd-resolved):**
  ```bash
  sudo resolvectl flush-caches
  ```

### 4. Switch to a Public DNS Server
If your ISP's DNS servers are down, you can manually switch your DNS servers to public ones:
* **Google Public DNS:**
  * Primary: `8.8.8.8`
  * Secondary: `8.8.4.4`
* **Cloudflare DNS:**
  * Primary: `1.1.1.1`
  * Secondary: `1.0.0.1`

### 5. Check the Hosts File
Ensure that no malicious or incorrect mappings exist in your local hosts file.
* **Windows path:** `C:\Windows\System32\drivers\etc\hosts`
* **macOS/Linux path:** `/etc/hosts`
Check for entries that override standard domains (e.g., mapping `google.com` to `127.0.0.1`).
