RICH DISC
A modern, lightweight, and customizable Discord Rich Presence manager with live preview, multi-engine media exploration, rotating states, and custom themes.

Features
Live Preview: 1:1 real-time preview of your Discord Presence profile card.

Media Engines: Built-in exploration powered by Nekos.best (free public API), Giphy, and Pixabay.

Rotational States: Automatic rotating custom state tags with configurable intervals.

Visual Themes: Modern AMOLED Dark SaaS design and minimal Flashbang light theme.

Infinite Scrolling: Balanced asynchronous masonry grid layout.

Time Continuity: Persistent timers across app and system restarts.

Multi-language: English and Spanish built-in, with support for custom JSON translation uploads.

Prerequisites (Linux Only)
If you are running on Linux, ensure you have the required GUI webview dependencies installed:

Debian / Ubuntu / Mint:

Bash
sudo apt update
sudo apt install -y python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-webkit2-4.0
Arch Linux / Manjaro:

Bash
sudo pacman -S webkit2gtk python-gobject
Fedora:

Bash
sudo dnf install -y webkit2gtk4.0 python3-gobject
Installation & Setup
Clone the repository:

Bash
git clone https://github.com/your-username/rich-disc.git
cd rich-disc
Install Python dependencies:

Bash
pip install -r requirements.txt
Run the application:

Bash
python main.py
License
This project is open source and licensed under the MIT License.
