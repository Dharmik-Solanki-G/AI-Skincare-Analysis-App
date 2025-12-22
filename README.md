# AI Skincare Analysis App - v1.0

🔬 **Ultra-accurate AI-powered skin analysis** with dermatologist-level diagnostics using local AI models via Ollama.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10+-green.svg)
![Ollama](https://img.shields.io/badge/Ollama-Local%20AI-purple.svg)

## ✨ Features

- **Two-Stage AI Analysis**: MiniCPM-V for diagnostics + DeepSeek R1 for treatment plans
- **Real MediaPipe Face Mesh**: 478 landmarks with full tesselation (900+ connections)
- **Visual Problem Markers**: Accurate location-based skin issue detection
- **Comprehensive Treatment Plans**: Product recommendations, routines, and lifestyle advice
- **Privacy-First**: All processing done locally via Ollama

---

## 🚀 Quick Start (One Command)

### Windows (PowerShell)
```powershell
.\setup.ps1
```

### Linux/Mac
```bash
chmod +x setup.sh && ./setup.sh
```

### Docker (Recommended)
```bash
docker-compose up --build
```

---

## 📋 Manual Setup

### Prerequisites
1. **Python 3.10+** - [Download](https://python.org/downloads)
2. **Ollama** - [Download](https://ollama.ai/download)

### Step 1: Clone Repository
```bash
git clone https://github.com/Dharmik-Solanki-G/AI-Skincare-Analysis-App.git
cd AI-Skincare-Analysis-App
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Setup Ollama Models
```bash
# Install required models
ollama pull minicpm-v:8b
ollama pull deepseek-r1:8b
```

### Step 4: Run Application
```bash
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

---

## 🐳 Docker Setup

### Option 1: Docker Compose (Easiest)
```bash
docker-compose up --build
```

### Option 2: Manual Docker Build
```bash
# Build image
docker build -t skincare-ai .

# Run container
docker run -p 8501:8501 -e OLLAMA_HOST=host.docker.internal:11434 skincare-ai
```

> **Note**: Ollama must be running on your host machine. Docker connects to it.

---

## 🔧 Configuration

| Environment Variable | Default | Description |
|---------------------|---------|-------------|
| `OLLAMA_HOST` | `localhost:11434` | Ollama server address |
| `STREAMLIT_PORT` | `8501` | Web UI port |

---

## 📁 Project Structure

```
AI-Skincare-Analysis-App/
├── app.py                    # Main Streamlit application
├── core/
│   ├── ai_engine.py          # Two-stage AI analysis engine
│   ├── ollama_engine.py      # Ollama API integration
│   ├── real_face_mesh.py     # MediaPipe face mesh (478 landmarks)
│   └── image_processor.py    # Image preprocessing
├── prompts/
│   ├── diagnostic_prompt.py  # Stage 1: Problem detection
│   └── treatment_prompt.py   # Stage 2: Treatment recommendations
├── visualization/
│   ├── annotator.py          # Visual markers
│   └── ui_components.py      # UI helpers
├── utils/
│   └── coordinate_parser.py  # AI output parsing
├── requirements.txt          # Python dependencies
├── Dockerfile               # Docker image
├── docker-compose.yml       # Docker Compose config
├── setup.ps1                # Windows setup script
└── setup.sh                 # Linux/Mac setup script
```

---

## 🎯 Models Used

| Stage | Model | Purpose |
|-------|-------|---------|
| 1 | `minicpm-v:8b` | Vision analysis - detects skin problems |
| 2 | `deepseek-r1:8b` | Text generation - treatment recommendations |

---

## 📝 License

MIT License - See [LICENSE](LICENSE) for details.

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

**Made with ❤️ for better skin health**
