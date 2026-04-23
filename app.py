import gradio as gr
import pandas as pd
import requests
import random
import os
import tempfile
from datetime import datetime
from sklearn.ensemble import RandomForestClassifier
import plotly.graph_objects as go
import plotly.express as px

try:
    from gtts import gTTS
except ImportError:
    gTTS = None

# --- CONFIGURATION ---
DEFAULT_LAT = 12.9716 
DEFAULT_LON = 77.5946

# --- IRON MAN / JARVIS THEME CSS ---
IRON_MAN_CSS = """
body, .gradio-container {
    background: linear-gradient(135deg, #1a0000 0%, #330000 100%) !important;
    color: #FFD700 !important;
    font-family: 'Orbitron', sans-serif !important;
}
h1, h2, h3, h4, h5, h6, label, p, span, div { color: #FFD700 !important; }
.gr-button-primary {
    background: linear-gradient(135deg, #FF4500 0%, #FF8C00 100%) !important;
    border: 2px solid #FFD700 !important;
    color: #FFFFFF !important;
    font-weight: bold !important;
}
.gr-button-primary:hover {
    background: linear-gradient(135deg, #FFD700 0%, #FFA500 100%) !important;
    box-shadow: 0 0 15px rgba(255, 215, 0, 0.6) !important;
}
textarea, input, .gr-text-input, .gr-textbox, .gr-dropdown {
    background-color: #330000 !important;
    color: #FFD700 !important;
    border: 1px solid #FF4500 !important;
}
.gr-dataframe, .gr-dataframe table {
    background-color: #1a0000 !important;
    color: #FFD700 !important;
}
.gr-block, .gr-box {
    background-color: rgba(51, 0, 0, 0.7) !important;
    border: 1px solid #FF4500 !important;
}
"""

# --- NEURAL RESPONDER ENGINE ---
class NeuralResponder:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=20, random_state=42)
        self.history = []
        self._train_initial()

    def _train_initial(self):
        X = [[random.randint(1, 10), random.uniform(0, 1), random.randint(18, 95)] for _ in range(50)]
        y = [1 if x[0] > 7 or x[2] > 75 else 0 for x in X]
        self.model.fit(X, y)

    def get_weather(self):
        try:
            res = requests.get(f"https://api.open-meteo.com/v1/forecast?latitude={DEFAULT_LAT}&longitude={DEFAULT_LON}&current_weather=true", timeout=5)
            return res.json().get("current_weather", {}).get("temperature", "N/A")
        except:
            return "N/A"

    def analyze_patient(self, severity, age, condition_score):
        temp = self.get_weather()
        risk = self.model.predict_proba([[severity, condition_score / 100, age]])[0][1]
        status = "🚨 CRITICAL" if risk > 0.7 else ("⚠️ WARNING" if risk > 0.4 else "✅ STABLE")
        return risk, status, temp

    def batch_analyze_patients(self, df):
        """Analyze multiple patients from uploaded CSV."""
        results = []
        for idx, row in df.iterrows():
            try:
                severity = int(row.get('Severity', 5))
                age = int(row.get('Age', 50))
                condition = int(row.get('Condition_Score', 50))
                patient_id = row.get('Patient_ID', f'P{idx+1}')
                
                risk, status, temp = self.analyze_patient(severity, age, condition)
                results.append({
                    'Patient_ID': patient_id,
                    'Age': age,
                    'Severity': severity,
                    'Condition': condition,
                    'Risk %': round(risk * 100, 1),
                    'Status': status,
                    'Temp °C': temp,
                    'Timestamp': datetime.now().strftime("%H:%M:%S")
                })
            except Exception as e:
                print(f"Error processing row {idx}: {e}")
        return pd.DataFrame(results)

responder = NeuralResponder()

# --- TACTICAL HUD VISUALIZATION ---
def create_risk_gauge(risk_percentage):
    """Create a visual risk gauge."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=risk_percentage,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "THREAT LEVEL"},
        delta={'reference': 50},
        gauge={
            'axis': {'range': [None, 100]},
            'bar': {'color': "#FFD700"},
            'steps': [
                {'range': [0, 33], 'color': "#228B22"},
                {'range': [33, 66], 'color': "#FF8C00"},
                {'range': [66, 100], 'color': "#DC143C"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    fig.update_layout(
        paper_bgcolor="#1a0000",
        font={'color': "#FFD700"},
        height=400
    )
    return fig

def create_risk_heatmap(df):
    """Create a heatmap of patient risks."""
    if len(df) == 0:
        return None
    
    pivot_data = df.pivot_table(values='Risk %', index='Patient_ID', aggfunc='mean')
    fig = px.bar(df, x='Patient_ID', y='Risk %', color='Status', 
                 title="PATIENT RISK DISTRIBUTION",
                 color_discrete_map={'🚨 CRITICAL': '#DC143C', '⚠️ WARNING': '#FF8C00', '✅ STABLE': '#228B22'})
    fig.update_layout(
        paper_bgcolor="#1a0000",
        plot_bgcolor="#330000",
        font={'color': "#FFD700"},
        xaxis={'title': 'Patient ID'},
        yaxis={'title': 'Risk %'}
    )
    return fig

# --- VOICE INTERFACE ---
def voice_dispatcher(audio_input):
    if audio_input is None:
        return None, "JARVIS: No audio detected. Please ensure microphone access is granted."
    
    zone = random.choice(["Sector Alpha", "Sector Beta", "Sector Gamma"])
    severity = random.randint(6, 10)
    risk, status, temp = responder.analyze_patient(severity, 65, 70)
    
    response_text = f"JARVIS: Update for {zone}. Status: {status}. Risk level: {round(risk*100, 1)}% detected. Ambient temperature: {temp} degrees. All systems nominal for dispatch."
    
    if gTTS:
        tts = gTTS(text=response_text, lang='en', slow=False)
        f = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
        tts.save(f.name)
        return f.name, response_text
    return None, response_text

def process_patient_upload(file):
    """Process uploaded patient CSV file."""
    if file is None:
        return None, "JARVIS: No file uploaded."
    
    try:
        df = pd.read_csv(file.name)
        results_df = responder.batch_analyze_patients(df)
        return results_df, f"JARVIS: Analyzed {len(results_df)} patients. Tactical HUD updated."
    except Exception as e:
        return None, f"JARVIS: Error processing file - {str(e)}"

# --- GRADIO UI ---
with gr.Blocks(css=IRON_MAN_CSS) as demo:
    gr.Markdown("# <span style='color:#FFD700;'>IRON MAN</span> <span style='color:#FF4500;'>PROTOCOL</span> <span style='color:#FFD700;'>V3.0</span> 🤖")
    gr.Markdown("### *JARVIS: Tactical Emergency Orchestration System*")
    
    with gr.Tabs():
        # TAB 1: VOICE COMMAND
        with gr.TabItem("🎙️ VOICE COMMAND"):
            with gr.Row():
                with gr.Column():
                    gr.Markdown("## Voice Directive")
                    audio_in = gr.Audio(label="🔴 RECORD DIRECTIVE", type="filepath", sources=["microphone"], streaming=False)
                    voice_btn = gr.Button("📤 SEND TO JARVIS", variant="primary")
                    audio_out = gr.Audio(label="🔊 JARVIS RESPONSE", autoplay=True)
                    text_out = gr.Textbox(label="📝 TRANSCRIPT", interactive=False, lines=3)
        
        # TAB 2: TACTICAL HUD
        with gr.TabItem("📊 TACTICAL HUD"):
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("## Real-Time Threat Assessment")
                    zone_in = gr.Dropdown(["Sector Alpha", "Sector Beta", "Sector Gamma"], label="SELECT SECTOR", value="Sector Alpha")
                    sev_sl = gr.Slider(1, 10, value=7, label="THREAT LEVEL", step=1)
                    scan_btn = gr.Button("🔍 SCAN SECTOR", variant="primary")
                    gauge_chart = gr.Plot(label="THREAT GAUGE")
                
                with gr.Column(scale=2):
                    gr.Markdown("## Operational Log")
                    table = gr.DataFrame(label="INCIDENT HISTORY", headers=["Zone", "Status", "Risk %", "Temp °C", "Time"])
        
        # TAB 3: PATIENT DATA ANALYSIS
        with gr.TabItem("🏥 PATIENT DATABASE"):
            gr.Markdown("## Upload Patient Data for Bulk Analysis")
            gr.Markdown("*Upload a CSV file with columns: Patient_ID, Age, Severity, Condition_Score*")
            
            with gr.Row():
                with gr.Column():
                    file_upload = gr.File(label="📁 UPLOAD PATIENT DATA (CSV)", file_types=[".csv"])
                    upload_btn = gr.Button("⚡ ANALYZE PATIENTS", variant="primary")
                
                with gr.Column():
                    upload_status = gr.Textbox(label="JARVIS STATUS", interactive=False)
            
            patient_results = gr.DataFrame(label="PATIENT ANALYSIS RESULTS")
            risk_chart = gr.Plot(label="RISK DISTRIBUTION HEATMAP")
    
    # --- INTERACTIVITY ---
    voice_btn.click(voice_dispatcher, inputs=audio_in, outputs=[audio_out, text_out])
    
    def scan_sector(zone, sev):
        responder.analyze_patient(sev, 65, 70)
        risk, status, temp = responder.analyze_patient(sev, 65, 70)
        gauge = create_risk_gauge(risk * 100)
        entry = {"Zone": zone, "Status": status, "Risk %": round(risk * 100, 1), "Temp °C": temp, "Time": datetime.now().strftime("%H:%M:%S")}
        responder.history.append(entry)
        return gauge, pd.DataFrame(responder.history).tail(10)
    
    scan_btn.click(scan_sector, inputs=[zone_in, sev_sl], outputs=[gauge_chart, table])
    
    def upload_patients(file):
        results_df, status = process_patient_upload(file)
        if results_df is not None:
            heatmap = create_risk_heatmap(results_df)
            return results_df, heatmap, status
        return None, None, status
    
    upload_btn.click(upload_patients, inputs=file_upload, outputs=[patient_results, risk_chart, upload_status])

if __name__ == "__main__":
    demo.launch()
