import socket
import tkinter as tk
import dns.resolver
import requests
import threading

# =========================
# Custom Data Structure
# =========================

class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None

    def insert(self, data):
        node = Node(data)
        if not self.head:
            self.head = node
            return
        cur = self.head
        while cur.next:
            cur = cur.next
        cur.next = node

    def to_text(self):
        cur = self.head
        output = ""
        while cur:
            output += str(cur.data) + "\n"
            cur = cur.next
        return output




# =========================
# Port Scanner (TARGETED VERSION)
# =========================

class PortScanner:
    def __init__(self, target, update_callback):
        self.target = target
        self.results = LinkedList()
        self.update_callback = update_callback

    def scan(self, start=1, end=8005): # Arguments kept for compatibility, but ignored
        self.update_callback(f"[*] Starting Targeted Port Scan...\n")
        
        # WE ONLY SCAN THESE PORTS NOW (Much faster!)
        ports_to_scan = [21, 22, 23, 80, 443, 3306, 8000, 8080]
        
        for port in ports_to_scan:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(3.0) 
                result = sock.connect_ex((self.target, port))
                
                if result == 0:
                    banner = self.grab_banner(sock)
                    msg = f"[OPEN] Port {port} | Banner: {banner}"
                    self.results.insert(msg)
                    self.update_callback(msg + "\n")
                
                sock.close()
            except:
                pass
        
        return self.results

    def grab_banner(self, sock):
        try:
            sock.send(b"HEAD / HTTP/1.1\r\n\r\n")
            return sock.recv(1024).decode(errors="ignore").strip()
        except:
            return "No banner"


# =========================
# DNS & Subdomain Enumeration
# =========================

class DNSScanner:
    def __init__(self, domain, update_callback):
        self.domain = domain
        self.results = LinkedList()
        self.update_callback = update_callback

    def enumerate(self):
        self.update_callback("\n[*] Starting DNS Enumeration...\n")
        subdomains = ["www", "mail", "ftp", "test", "dev", "admin"]
        
        if self.is_ip(self.domain):
            msg = "[-] Target is an IP address. Skipping DNS scan."
            self.results.insert(msg)
            self.update_callback(msg + "\n")
            return self.results

        for sub in subdomains:
            try:
                full = f"{sub}.{self.domain}"
                dns.resolver.resolve(full, "A")
                msg = f"[FOUND] Subdomain: {full}"
                self.results.insert(msg)
                self.update_callback(msg + "\n")
            except:
                pass
        return self.results

    def is_ip(self, address):
        try:
            socket.inet_aton(address)
            return True
        except socket.error:
            return False


# =========================
# Web Directory Enumeration
# =========================

class WebEnumerator:
    def __init__(self, target, update_callback):
        self.target = target
        self.results = LinkedList()
        self.update_callback = update_callback

    def enumerate(self):
        self.update_callback("\n[*] Starting Web Directory Enumeration...\n")
        # Added more common paths
        paths = ["admin", "login", "images", "css", "uploads", "robots.txt", "secret"]
        
        # Check standard web port (80) and Python server port (8000)
        ports_to_check = [80, 8000]
        
        for port in ports_to_check:
            for path in paths:
                url = f"http://{self.target}:{port}/{path}"
                try:
                    r = requests.get(url, timeout=1)
                    
                    # FIXED: Accept 200 (OK), 403 (Forbidden), 401 (Unauthorized), 301 (Redirect)
                    if r.status_code in [200, 301, 302, 401, 403]:
                        msg = f"[FOUND] Directory: {url} (Status: {r.status_code})"
                        self.results.insert(msg)
                        self.update_callback(msg + "\n")
                except:
                    pass
        return self.results


# =========================
# Report Writer
# =========================

def save_report(content):
    with open("scan_report.txt", "w") as f:
        f.write(content)


# =========================
# GUI
# =========================

class ReconGUI:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Ethical Reconnaissance Tool (Final Fixed)")

        tk.Label(self.window, text="Target IP / Domain").pack()
        self.target_entry = tk.Entry(self.window, width=40)
        self.target_entry.pack()

        self.scan_button = tk.Button(self.window, text="Run Scan", command=self.start_scan_thread)
        self.scan_button.pack()

        self.output = tk.Text(self.window, height=30, width=90)
        self.output.pack()

        self.window.mainloop()

    def append_text(self, text):
        self.output.insert(tk.END, text)
        self.output.see(tk.END)

    def start_scan_thread(self):
        self.scan_button.config(state=tk.DISABLED)
        self.output.delete("1.0", tk.END)
        
        scan_thread = threading.Thread(target=self.run_scan)
        scan_thread.daemon = True
        scan_thread.start()

    def run_scan(self):
        target = self.target_entry.get()
        
        port_results = PortScanner(target, self.append_text).scan()
        dns_results = DNSScanner(target, self.append_text).enumerate()
        web_results = WebEnumerator(target, self.append_text).enumerate()

        report = (
            "=== PORT SCAN RESULTS ===\n"
            + port_results.to_text()
            + "\n=== DNS ENUMERATION ===\n"
            + dns_results.to_text()
            + "\n=== WEB DIRECTORY ENUMERATION ===\n"
            + web_results.to_text()
        )

        self.append_text("\n[+] Scan Complete. Report saved to scan_report.txt\n")
        save_report(report)
        self.scan_button.config(state=tk.NORMAL)


# =========================
# Entry Point
# =========================

if __name__ == "__main__":
    ReconGUI()