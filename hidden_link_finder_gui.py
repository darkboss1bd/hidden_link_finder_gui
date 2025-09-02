import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import requests
from bs4 import BeautifulSoup
import re
import threading
import time
import webbrowser

# ============ GUI Application ============
class HiddenLinkFinder:
    def __init__(self, root):
        self.root = root
        self.root.title("🔗 Advanced Hidden Link Finder - by darkboss1bd")
        self.root.geometry("900x700")
        self.root.config(bg="#0e0e0e")
        self.root.resizable(True, True)

        # Icon (optional) - you can add a .ico file
        # root.iconbitmap('hacker.ico')

        self.create_banner()
        self.create_widgets()
        self.apply_hacker_style()

    def create_banner(self):
        banner_text = """
    ██╗  ██╗ ██████╗ ████████╗ █████╗ ██████╗ ██╗     ███████╗
    ╚██╗██╔╝██╔═══██╗╚══██╔══╝██╔══██╗██╔══██╗██║     ██╔════╝
     ╚███╔╝ ██║   ██║   ██║   ███████║██████╔╝██║     █████╗  
     ██╔██╗ ██║   ██║   ██║   ██╔══██║██╔══██╗██║     ██╔══╝  
    ██╔╝ ██╗╚██████╔╝   ██║   ██║  ██║██║  ██║███████╗███████╗
    ╚═╝  ╚═╝ ╚═════╝    ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝
            [⚡] Advanced Hidden Link Scanner [⚡]
            [👤] Coded with pride by: darkboss1bd
        """
        banner_label = tk.Label(
            self.root,
            text=banner_text,
            font=("Consolas", 10),
            fg="#00ff00",
            bg="#0e0e0e",
            justify="left",
            anchor="w"
        )
        banner_label.pack(pady=10)

    def create_widgets(self):
        # Input Frame
        input_frame = tk.Frame(self.root, bg="#0e0e0e")
        input_frame.pack(pady=10, fill="x", padx=20)

        tk.Label(input_frame, text="🌐 Enter Website URL:", fg="cyan", bg="#0e0e0e", font=("Arial", 12)).pack(side="left")
        
        self.url_entry = tk.Entry(input_frame, width=50, font=("Arial", 12), bd=3, relief="sunken")
        self.url_entry.pack(side="left", padx=10, ipady=3)

        self.scan_btn = tk.Button(input_frame, text="🔍 Scan Now", command=self.start_scan, bg="#00ff00", fg="black", font=("Arial", 10, "bold"), width=12)
        self.scan_btn.pack(side="left", padx=5)

        # Progress Bar
        self.progress = ttk.Progressbar(self.root, orient="horizontal", length=860, mode="indeterminate")
        self.progress.pack(pady=10)

        # Output Text Area
        tk.Label(self.root, text="🔎 Scan Results:", fg="yellow", bg="#0e0e0e", font=("Arial", 12)).pack(anchor="w", padx=20)
        self.output_area = scrolledtext.ScrolledText(
            self.root,
            wrap=tk.WORD,
            height=25,
            width=110,
            font=("Courier New", 10),
            bg="#111",
            fg="#00ff00",
            insertbackground="white",
            bd=2,
            relief="solid"
        )
        self.output_area.pack(padx=20, pady=10, fill="both", expand=True)

        # Footer
        footer = tk.Label(
            self.root,
            text="darkboss1bd © 2025 | Ethical Hacking Tool | Stay Legal & Stay Smart",
            fg="gray",
            bg="#0e0e0e",
            font=("Arial", 9),
            cursor="hand2"
        )
        footer.pack(side="bottom", pady=5)
        footer.bind("<Button-1>", lambda e: webbrowser.open("https://github.com/darkboss1bd"))

    def apply_hacker_style(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TProgressbar", thickness=10, background="#00ff00", troughcolor="#111", bordercolor="#00ff00")

    def start_scan(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("⚠️ Input Error", "Please enter a valid URL!")
            return

        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url

        # Clear previous results
        self.output_area.delete(1.0, tk.END)
        self.output_area.insert(tk.END, f"[🚀] Starting scan on: {url}\n[⚙️] Scanning for hidden links...\n\n")
        self.progress.start(10)

        # Run scan in a separate thread to avoid freezing GUI
        thread = threading.Thread(target=self.scan_website, args=(url,), daemon=True)
        thread.start()

    def scan_website(self, url):
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
        except Exception as e:
            self.root.after(0, lambda: self.output_area.insert(tk.END, f"[❌] Error: {str(e)}\n"))
            self.progress.stop()
            return

        soup = BeautifulSoup(response.text, 'html.parser')
        hidden_links = []

        # 1. CSS Hidden Links
        for a_tag in soup.find_all('a', href=True):
            style = a_tag.get('style', '')
            if 'display:none' in style or 'visibility:hidden' in style:
                hidden_links.append({
                    'type': 'CSS Hidden',
                    'url': a_tag['href'],
                    'text': a_tag.get_text(strip=True)[:50]
                })

        # 2. Off-screen positioning
        if 'position:absolute' in style and ('left:-' in style or 'top:-' in style):
            hidden_links.append({
                'type': 'Off-Screen Link',
                'url': a_tag['href'],
                'text': a_tag.get_text(strip=True)[:50]
            })

        # 3. Links in HTML Comments
        comments = soup.find_all(string=lambda text: isinstance(text, str) and 'href' in text and text.startswith('<!--'))
        for comment in comments:
            found = re.findall(r'href=[\'"](https?://[^\'"]+)[\'"]', comment)
            for link in found:
                hidden_links.append({
                    'type': 'In Comment',
                    'url': link,
                    'text': 'Found in HTML comment'
                })

        # 4. JavaScript Links
        scripts = soup.find_all('script')
        js_patterns = [
            r'(https?://[^\s"\'>]+?/[\w/\.#-]+)',
            r"window\.location\.href\s*=\s*[\'\"](https?://[^\s\'\"]+)[\'\"]",
            r"window\.open\([\'\"](https?://[^\s\'\"]+)[\'\"]"
        ]
        for script in scripts:
            if script.string:
                for pattern in js_patterns:
                    matches = re.findall(pattern, script.string)
                    for match in matches:
                        if len(match) > 10:
                            hidden_links.append({
                                'type': 'JavaScript Link',
                                'url': match,
                                'text': 'Found in JS code'
                            })

        # 5. Iframes
        for iframe in soup.find_all('iframe', src=True):
            hidden_links.append({
                'type': 'Iframe Source',
                'url': iframe['src'],
                'text': 'Embedded content'
            })

        # Display Results in GUI
        self.root.after(0, self.display_results, url, hidden_links)

    def display_results(self, url, links):
        self.progress.stop()
        self.output_area.insert(tk.END, f"\n{'='*60}\n")
        self.output_area.insert(tk.END, f"🎯 Target: {url}\n")
        self.output_area.insert(tk.END, f"🔍 Total Hidden Links Found: {len(links)}\n")
        self.output_area.insert(tk.END, f"{'='*60}\n\n")

        if not links:
            self.output_area.insert(tk.END, "[✅] No hidden links detected. Site looks clean!\n\n")
        else:
            for i, link in enumerate(links, 1):
                self.output_area.insert(tk.END, f"[🔗 {i}] Type: {link['type']}\n")
                self.output_area.insert(tk.END, f"      URL: {link['url']}\n")
                self.output_area.insert(tk.END, f"      Info: {link['text']}\n\n")
                self.output_area.see(tk.END)  # Auto-scroll

        # Add credits
        self.output_area.insert(tk.END, f"\n{'-'*50}\n")
        self.output_area.insert(tk.END, "✅ Scan completed.\n")
        self.output_area.insert(tk.END, "👤 Tool by: darkboss1bd | Use responsibly.\n")
        self.output_area.see(tk.END)

# ============ Run Application ============
if __name__ == "__main__":
    root = tk.Tk()
    app = HiddenLinkFinder(root)
    root.mainloop()