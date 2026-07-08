# Adaptive AI-Assisted Interfaces for Urban Sound Classification

This repository contains the code, testing data, and final thesis report for a research project evaluating AI-driven annotation pipelines for urban sound events. 

## 📊 Research Abstract & Key Findings
Urban sound annotation is critical for smart-city applications but is highly expensive to label. This project conducted a within-subjects study (N = 24) to compare three static annotation interfaces against a novel **adaptive interface** that modulates AI suggestions in real time based on user behavior. 

**Results demonstrated that behavior-aware adaptation significantly improves human-AI workflows:**
*   **Label Accuracy:** The adaptive interface matched the best static configuration (79% vs. 81%).
*   **Interval Accuracy:** Outperformed static variants (44% vs. 41%).
*   **Mitigated AI Reliance:** Substantially reduced user overreliance on incorrect AI suggestions for labels (3% vs. 9%) and intervals (15% vs. 66%).

## 📂 Repository Structure
*   `/code` - The Python/FastAPI framework and adaptive algorithm driving the interface.
*   `/testing` - Raw user metrics, suggestion logs, and post-test study questionnaires.
*   `/docs` - [**Full Thesis Report (PDF)**](./docs/Marko_Stosic_Thesis.pdf) detailing the interface design, evaluation methodology, and complete findings.

## ⚙️ Tech Stack
*   **Backend:** Python, FastAPI, Uvicorn
*   **Machine Learning / Audio:** PyTorch, PANNs inference, Librosa, Scikit-learn
*   **Data Processing:** NumPy, Pandas, SciPy

## 🚀 Deployment & Installation
The annotation interface is designed to be served using Uvicorn behind systemd on an Ubuntu server. 

**1. Set up the environment:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**2. Configure systemd service (`/etc/systemd/system/sound-class.service`):**
```ini
[Unit]
Description=Sound Classification Annotation Service
After=network.target

[Service]
User=youruser
WorkingDirectory=/opt/sound-classification/code
ExecStart=/opt/sound-classification/code/venv/bin/uvicorn ui.server:app --host 0.0.0.0 --port 8080
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

**3. Reload and execute:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable sound-class.service
sudo systemctl start sound-class.service
```
*The interface will be accessible at `http://<server-ip>:8080`.*

