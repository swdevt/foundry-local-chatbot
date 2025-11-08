# Foundry Local Chatbot

A lightweight Flask app for local interaction with **Microsoft Foundry Local models** using OpenAI API compatible calls.

## Dependencies

- flask
- openai
- foundry-local-sdk

## Setup

```bash
# 1. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Open `app.py` and update the FOUNDRY_API_URL with your Foundry Local endpoint

# 4. Start the server
python3 app.py

```

### Access the Chatbot

Visit [http://localhost:5000](http://localhost:5000) in your browser to chat with your local model.

---

### Helpful Foundry CLI Commands

```bash
# Model management
foundry model --help
foundry model list
foundry model run <model>
foundry model info <model>
foundry model info <model> --license
foundry model download <model>
foundry model load <model>
foundry model unload <model>

# Service control
foundry service --help
foundry service start
foundry service stop
foundry service restart
foundry service status
foundry service ps
foundry service diag
foundry service set <options>

# Cache management
foundry cache --help
foundry cache location
foundry cache list
foundry cache cd <path>
foundry cache remove <model>
```

