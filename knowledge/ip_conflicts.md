# Troubleshooting IP Address Conflicts

An IP address conflict occurs when two or more devices on the same network are assigned the same IP address. This results in one or both devices losing network connectivity or experiencing intermittent dropouts.

## Symptoms of IP Conflicts
* OS alerts stating: "Windows has detected an IP address conflict" or "Another device on the network is using your computer's IP address."
* Frequent, unpredictable disconnection from the local network.
* Intermittent connection where speed drops to zero, then recovers, or ping results show high packet loss.

## Common Causes
1. **Static IP Configuration:** Two devices have been manually configured with the same static IP address.
2. **DHCP Server Error:** The DHCP server (usually the router) assigns an IP address that is already in use by a device with a static IP.
3. **Ad-hoc Networks / Rogue DHCP:** Another DHCP server (like a misconfigured router or virtual machine) is active on the network and handing out overlapping IP ranges.

## Step-by-Step Troubleshooting

### 1. Release and Renew DHCP Lease
Forcing your device to request a new IP address from the DHCP server can resolve conflicts.
* **On Windows:**
  Open Command Prompt and run:
  ```cmd
  ipconfig /release
  ipconfig /renew
  ```
* **On macOS/Linux:**
  For macOS, toggle Wi-Fi off and on, or run:
  ```bash
  sudo ipconfig set en0 DHCP
  ```
  On Linux, restart the network manager or request a new lease:
  ```bash
  sudo dhclient -r
  sudo dhclient
  ```

### 2. Identify the Conflicting Device
You can use the ARP (Address Resolution Protocol) table to find the MAC address of the device causing the conflict.
```bash
arp -a
```
Look for the conflicting IP address and note its physical (MAC) address. This can help you locate the physical machine or device on the network.

### 3. Check for Static IPs
Ensure your router or host machine is not overriding dynamic settings:
* Check your Network Adapter properties to ensure IPv4 is set to "Obtain an IP address automatically (DHCP)".
* If you must use static IPs, ensure they are configured outside of the DHCP server's dynamic allocation pool.

### 4. Restart the Router
If the router's DHCP lease table is corrupted, restarting the router will clear the DHCP leases and allow all devices to request fresh IPs.
1. Unplug the router's power cable.
2. Wait 30 seconds.
3. Plug the power cable back in and wait for the lights to stabilize.
