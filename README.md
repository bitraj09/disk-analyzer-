🚀 Features

📊 Folder-wise disk usage analysis

📈 Pie / Bar chart visualization

🔍 Large file & duplicate detection

🧹 Junk/temporary file suggestions

💾 Multi-drive support (C:, D:, etc.)

🧵 Multithreaded fast scanning

🔐 Admin-safe disk operations

📝 Logging system

🛠 Requirements

Python 3.10 or higher

pip

Virtual environment (recommended)

All dependencies are listed in:

requirements.txt

📦 Installation Guide
1️⃣ Clone Repository
git clone https://github.com/your-username/disk-analyzer.git
cd disk-analyzer

2️⃣ Create Virtual Environment (Recommended)
On Windows:
python -m venv venv
venv\Scripts\activate

On Linux / WSL / macOS:
python3 -m venv venv
source venv/bin/activate


You should see (venv) in your terminal.

3️⃣ Install Dependencies
pip install -r requirements.txt

▶️ How to Run the Application
On Windows:
python main.py

On Linux / WSL:
python3 main.py

📂 Project Structure
disk-analyzer/
│
├── core/              # Core disk analysis logic
├── gui/               # PyQt6 UI components
├── utils/             # Helper utilities
├── logs/              # Application logs
├── main.py            # Entry point
├── config.py          # Configuration settings
├── logger.py          # Logging setup
├── requirements.txt   # Dependencies

⚠️ Notes

Run with administrator privileges for advanced disk operations.

GUI support in WSL requires Windows 11 (WSLg) or X Server.
