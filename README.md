# README.md[cite: 8]

RICH DISC
A modern, lightweight, and customizable Discord Rich Presence manager with live preview, multi-engine media exploration, rotating states, and custom themes.[cite: 8]

Features
Live Preview: 1:1 real-time preview of your Discord Presence profile card.[cite: 8]

Media Engines: Built-in exploration powered by Nekos.best (free public API), Giphy, and Pixabay.[cite: 8]

Rotational States: Automatic rotating custom state tags with configurable intervals.[cite: 8]

Visual Themes: Modern AMOLED Dark SaaS design and minimal Flashbang light theme.[cite: 8]

Infinite Scrolling: Balanced asynchronous masonry grid layout.[cite: 8]

Time Continuity: Persistent timers across app and system restarts.[cite: 8]

Multi-language: English and Spanish built-in, with support for custom JSON translation uploads.[cite: 8]

Prerequisites (Linux Only)
If you are running on Linux, ensure you have the required GUI webview dependencies installed:[cite: 8]

Debian / Ubuntu / Mint:[cite: 8]

Bash
sudo apt update
sudo apt install -y python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-webkit2-4.0[cite: 8]
Arch Linux / Manjaro:[cite: 8]

Bash
sudo pacman -S webkit2gtk python-gobject[cite: 8]
Fedora:[cite: 8]

Bash
sudo dnf install -y webkit2gtk4.0 python3-gobject[cite: 8]
Installation & Setup
Clone the repository:[cite: 8]

Bash
git clone https://github.com/tachyondeuwi-lgtm/rich-disc.git
cd rich-disc[cite: 8]
Install Python dependencies:[cite: 8]

Bash
pip install -r requirements.txt[cite: 8]
Run the application:[cite: 8]

Bash
python main.py[cite: 8]
License
This project is open source and licensed under the MIT License.[cite: 8]