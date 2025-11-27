<p align="center">
  <a href="https://github.com/Yaxin9Luo/Open_CaptchaWorld">
    <img src="./assets/band_image.png" style="height: 10em" alt="Open CaptchaWorld" />
  </a>
</p>
<div align="center">

[![Open In Spaces](https://img.shields.io/badge/🤗-Open%20In%20Spaces-blue)](https://huggingface.co/spaces/OpenCaptchaWorld/platform)
[![Dataset](https://img.shields.io/badge/%F0%9F%93%A6-dataset-orange)](https://huggingface.co/datasets/OpenCaptchaWorld/Open_CaptchaWorld)
![Version](https://img.shields.io/badge/version-1.5.0-blue)
![License](https://img.shields.io/badge/license-MIT-orange)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/downloads/release/python-3100/)

</div>

> **Note**: This project is based on [OpenCaptchaWorld](https://github.com/MetaAgentX/OpenCaptchaWorld.git) by MetaAgentX. We have extended it with additional features including adaptive tool selection, enhanced CAPTCHA solving strategies, and improved agent frameworks.



A comprehensive web-based platform for testing and benchmarking Multimodal LLM Web Agents on CAPTCHA-style puzzles. This project provides an environment to evaluate how artificial intelligence systems perform on a variety of visual puzzles resembling CAPTCHAs (Completely Automated Public Turing tests to tell Computers and Humans Apart). 

This project extends the original [OpenCaptchaWorld](https://github.com/MetaAgentX/OpenCaptchaWorld.git) with enhanced CAPTCHA solving capabilities, adaptive tool selection, and improved agent frameworks. Below are some examples from Open CaptchaWorld.

<div align="center">
  <img src="./assets/captcha_example.png" alt="CAPTCHA Demo" width="800px">
</div>

## 🌟 Overview

Open CaptchaWorld enables systematic evaluation of multimodal AI capabilities through CAPTCHA-style puzzles. It provides a controlled environment for testing how well LLM Web Agents can:

- Perceive and understand visual elements
- Extract relevant information from images
- Generate appropriate responses to visual puzzles
- Interact with web interfaces to solve tasks

The system includes a variety of CAPTCHA types ranging from basic (count dice) to complex (rotate objects to match reference direction), providing a comprehensive assessment of AI visual reasoning capabilities.

## 🎯 About This Project

### Project Source

This project is based on [OpenCaptchaWorld](https://github.com/MetaAgentX/OpenCaptchaWorld.git) by MetaAgentX. We have extended the original platform with additional features and improvements.

### Why CAPTCHA Solving Matters

Modern web interfaces increasingly rely on CAPTCHA systems to differentiate between human users and automated systems. This presents a significant challenge for LLM Web Agents attempting to navigate and interact with the real world:

1. **Real-World Deployment Barrier:** Web Agents frequently get stuck on websites that include CAPTCHA tests, significantly slowing down their deployment for everyday real-world usage. Without the ability to solve these challenges, LLM Web Agents cannot fully realize their potential as digital assistants.

2. **Outdated Evaluation Methods:** Many traditional CAPTCHAs can now be easily solved by specialized detection and classification models, making them poor benchmarks for evaluating the complete reasoning, visual understanding, and interaction capabilities of modern Web Agents.

### Our Extensions

This project extends OpenCaptchaWorld with several enhancements:

1. **Adaptive Tool Selection:** LLM-guided intelligent tool selection system that learns from feedback to improve CAPTCHA solving accuracy.

2. **Enhanced CAPTCHA Solving Tools:** Specialized tools and strategies for different CAPTCHA types, including detailed hints and step-by-step solving approaches.

3. **Improved Agent Frameworks:** Extended support for browser-use and CrewAI frameworks with better integration and tooling.

4. **Learning Capabilities:** Dynamic keyword expansion and performance tracking to continuously improve tool selection.

By extending OpenCaptchaWorld, we aim to provide researchers and developers with enhanced tools for evaluating and improving Web Agents' CAPTCHA-solving capabilities.

## 🧪 Benchmark CLI

To make it easy to experiment with different multimodal LLM backbones, the repository now ships with an agent-friendly CLI built on top of the bundled `browser-use` framework.

```bash
# Basic usage
python -m agent_frameworks.browseruse_cli \
    --url http://127.0.0.1:5000 \
    --llm anthropic \
    --limit 5
```

The CLI launches a `browser-use` agent and asks it to solve puzzles directly in the running web UI. Switch providers with `--llm` (supported values: `browser-use`, `openai`, `anthropic`, `google`, `groq`, `azure-openai`) and pass `--model` when a backend needs an explicit checkpoint (for example `--llm openai --model gpt-4o`). Use `--use-cloud` to run against Browser Use Cloud or `--headless` for local headless testing.

> Tip: Provide provider API keys through environment variables (`BROWSER_USE_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, etc.) before running the CLI. Or for more convient, set up all in .env.example file once, then you are free to go.

### 🎯 CAPTCHA Solving Features

The CLI includes specialized tools to help agents solve CAPTCHAs more effectively:

#### 1. **Built-in Hints** (`--use-hints`)
Enable contextual hints for each CAPTCHA type:
```bash
python -m agent_frameworks.browseruse_cli --use-hints --limit 5
```

#### 2. **Detailed Strategies** (`--use-tools`)
Provides step-by-step solving strategies embedded in the prompt:
```bash
python -m agent_frameworks.browseruse_cli --use-tools --limit 5
```

#### 3. **Adaptive Tool Selection** (`--adaptive-selection`) ✨ NEW
LLM-guided intelligent tool selection with learning from feedback:
```bash
# Enable adaptive selection (learns from real CAPTCHA feedback)
python -m agent_frameworks.browseruse_cli \
    --adaptive-selection \
    --limit 10
```

**How Adaptive Selection Works:**
1. **LLM Analysis**: Analyzes the CAPTCHA problem and recommends Top-2 tools (1 LLM call)
2. **Execution**: Executes the recommended tool
3. **Real Feedback**: Gets success/failure from CAPTCHA system
4. **Learning**: Updates tool selection statistics and keywords
5. **Fallback**: If first tool fails (confidence < 0.6), tries second tool

**Benefits:**
- ✅ Learns from experience (history saved in `agent_frameworks/tools/tool_history.json`)
- ✅ Dynamic keyword expansion
- ✅ Improved accuracy on complex/new CAPTCHA types
- ✅ Only 1 extra LLM call per problem

**Configuration:**
```bash
# Adjust confidence threshold (default: 0.6)
--adaptive-confidence-threshold 0.7

# Custom history file location
--adaptive-history-file /path/to/history.json
```

### 📚 Examples

```bash
# Example 1: Quick test with hints
python -m agent_frameworks.browseruse_cli --use-hints --limit 3

# Example 2: Detailed strategies
python -m agent_frameworks.browseruse_cli --use-tools --limit 5

# Example 3: Adaptive learning (recommended for best results)
python -m agent_frameworks.browseruse_cli \
    --adaptive-selection \
    --adaptive-confidence-threshold 0.6 \
    --limit 10 \
    --verbose

# Example 4: Combine all features
python -m agent_frameworks.browseruse_cli \
    --use-hints \
    --use-tools \
    --adaptive-selection \
    --limit 10
```

For more details, see: `agent_frameworks/tools/README.md`

### 🚀 Quick Start Guide

#### Step 1: Start the Server

**Terminal 1**:
```bash
python app.py
```
Server will run at `http://127.0.0.1:5000` (or check the displayed address)

#### Step 2: Run Adaptive Selection

**Terminal 2**:
```bash
source .venv/bin/activate
export ANTHROPIC_API_KEY="your-key-here"  # Or set in .env

python -m agent_frameworks.browseruse_cli \
    --url http://127.0.0.1:5000 \
    --adaptive-selection \
    --limit 5 \
    --llm anthropic \
    --verbose
```

#### Step 3: View Results

- **Logs**: `agent_logs/browseruse_run_*.log`
- **Learning History**: `agent_frameworks/tools/tool_history.json`
- **Statistics**: Shown at end of run

**Example Output**:
```
ADAPTIVE SELECTION STATISTICS
Total problems solved: 5
Overall success rate: 80.00%
Tool performance:
  - Dice_Count: 100.00% (2 attempts)
  - Image_Matching: 66.67% (3 attempts)
```

### 🤖 CrewAI CLI (agent framework option)

Prefer orchestrating agents with CrewAI? Install the optional dependencies and launch the dedicated CLI:

```bash
pip install crewai "crewai-tools[playwright]" langchain-openai

python -m agent_frameworks.crewai_cli --url http://127.0.0.1:5000 --limit 3 --provider openai --model gpt-4o-mini
```

- Switch providers with `--provider` (`openai`, `anthropic`, `google`, `groq`, `azure-openai`) and pass `--model` to target a specific checkpoint when required.
- CrewAI relies on LangChain provider packages (e.g. `langchain-anthropic`, `langchain-google-genai`, `langchain-groq`) and expects the appropriate API keys in your environment (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GOOGLE_API_KEY`, `GROQ_API_KEY`, etc.).
- Install `crewai-tools[playwright]` to enable the bundled `BrowserTool`, which lets the Crew interact with the OpenCaptchaWorld page.
- **Notice: when we conducted our experiments, CrewAI (and the LangChain stack it sits on) still depends on Pydantic v1, which isn’t compatible with Python 3.14+. You may need to create a new virtual env with Python 3.12.**

## 🏗 Project Structure


```
Open CaptchaWorld/
├── app.py                    # Main Flask application
├── requirements.txt          # Python dependencies
├── README.md                 # Project documentation
├── captcha_data/             # Directory containing CAPTCHA types and puzzles
│   ├── Dice_Count/          
│   ├── Geometry_Click/       
│   ├── Rotation_Match/       
│   └── ... (17 more types)   
├── static/                   # Static assets
│   ├── css/
│   │   └── style.css         # CSS styling
│   └── js/
│       └── script.js         # Frontend JavaScript code
└── templates/                # HTML templates
    └── index.html            # Main application page
```


## 🧩 CAPTCHA Types

Open CaptchaWorld includes 20 distinct CAPTCHA types, each testing different visual reasoning capabilities:

1. **Dice_Count**: Count and sum numbers on dice
2. **Geometry_Click**: Click on a specific geometric shape
3. **Rotation_Match**: Rotate an object to match a reference orientation
4. **Slide_Puzzle**: Drag a component to a target position
5. **Unusual_Detection**: Identify unusual items in a grid
6. **Image_Recognition**: Select images matching a description
7. **Bingo**: Swap positions to create a line of matching images
8. **Image_Matching**: Match similar images
9. **Patch_Select**: Select grid squares containing specific objects
10. **Dart_Count**: Select an image where darts sum to a target number
11. **Object_Match**: Match the number of objects to a reference
12. **Select_Animal**: Identify a specific animal in a grid
13. **Coordinates**: Move an object to specified coordinates
14. **Path_Finder**: Navigate to a target position
15. **Place_Dot**: Place a dot at a specific location
16. **Connect_icon**: Connect matching icons
17. **Click_Order**: Click items in a specific sequence
18. **Hold_Button**: Hold a button for a specified duration
19. **Misleading_Click**: Click in the correct area, avoiding distractions
20. **Pick_Area**: Select a specific area in an image

Each type has its own directory in `captcha_data/` containing puzzle images and a `ground_truth.json` file with solutions.

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or higher

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/username/Open-CaptchaWorld.git
   cd Open-CaptchaWorld
   ```

2. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. You can just git clone, the data is already in captcha_data/, Or download the data from: https://huggingface.co/datasets/OpenCaptchaWorld/Open_CaptchaWorld, mkae them as captcha_data/ folder     
### Running the Application

Start the Flask application:
```bash
python app.py
```
The application will be available at: `http://10.14.0.2:7860/`

## 📝 Usage

### Web Interface

The web interface allows interaction with the CAPTCHA puzzles:

1. Navigate to `http://10.14.0.2:7860/` or you can navigate the huggingface space platform directly `https://huggingface.co/spaces/YaxinLuo/Open_CaptchaWorld`
2. A random CAPTCHA puzzle will be displayed
3. Add the server address to your agent's prompt
4. Aha! Just need to wait for your agents to solve the puzzles

## 🙏 Acknowledgments

This project is based on [OpenCaptchaWorld](https://github.com/MetaAgentX/OpenCaptchaWorld.git) by MetaAgentX. We thank the original authors for their excellent work and for making this platform available to the community.

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

<div align="center">
  <p>Built with ❤️ for advancing Web LLM Agents research</p>
</div> 
