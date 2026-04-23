# iron-man-protocol-v3
AI-powered emergency orchestration with JARVIS, real-time weather, and bulk patient data analytics 🤖📊
# 🚀 IRON MAN PROTOCOL V3.0 🤖

<div align="center">

[![Live Demo](https://img.shields.io/badge/Initiate_Live_Protocol-Hugging_Face-orange?style=for-the-badge&logo=huggingface&logoColor=white )](https://huggingface.co/spaces/DivJarvis/iron-man-protocol-v3 )

**"JARVIS: All systems are go. Protocol V3.0 is live."**

</div>

---

## 🌐 Live Command Center
To see the system in action, click the button above or use the direct link below:
👉 **[Launch Iron Man Protocol V3.0](https://huggingface.co/spaces/DivJarvis/iron-man-protocol-v3)**

---

## 🌟 Operational Capabilities
- **📊 Tactical HUD:** Dynamic risk gauges and distribution heatmaps powered by Plotly.
- **🏥 Bulk Patient Analysis:** Upload CSV files for instant AI risk scoring across entire datasets.
- **🎙️ JARVIS Voice Command:** Direct, hands-free AI interaction for rapid directives.
- **🌤️ Environmental Scan:** Real-time weather integration via Open-Meteo API for dynamic risk adjustment.
- **🧠 Predictive AI Engine:** Scikit-Learn RandomForest model analyzing patient age, severity, and health condition.

## 🛠️ Activation & Technical Setup

To run the **Iron Man Protocol V3.0** on your local machine, follow these precise steps. These commands will set up your environment, install the JARVIS core libraries, and launch the command interface.

### 1️⃣ Clone the Repository
This command downloads a complete copy of the source code from GitHub to your computer.
```bash
git clone https://github.com/DivJarvis/iron-man-protocol-v3.git
cd iron-man-protocol-v3
 Initialize Virtual Environment
# For Windows:
python -m venv venv
venv\Scripts\activate

# For Mac/Linux:
python3 -m venv venv
source venv/bin/activate

Install JARVIS Core Dependencies
pip install -r requirements.txt

Initiate Protocol
This final command wakes up JARVIS and launches the web interface.
python app.py

Access the Interface
Once the terminal says Running on local URL, open your browser and navigate to:
👉 http://127.0.0.1:7860

🔬 System Architecture
AI Model: RandomForestClassifier trained on multi-parameter patient data.
Data Pipeline: Real-time JSON ingestion from Open-Meteo REST API.
Voice Protocol: Google Text-to-Speech (gTTS ) engine integration.
Visualizations: Dynamic SVG/HTML5 rendering via Plotly.
