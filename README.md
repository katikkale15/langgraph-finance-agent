# 📈 AI Portfolio Copilot

An autonomous, privacy-first AI financial assistant built with **LangGraph**, **Streamlit**, and **Ollama**. Connected directly to your ICICI Direct demat account via the **Breeze Connect API**, it provides real-time portfolio analysis, risk assessment, and smart M&A (Mergers & Acquisitions) news scanning.

Because it uses local LLMs, **your financial data never leaves your machine.**

---

## 📸 App Interface

![Chat Interface](docs/screenshot1.png)
*Caption: Chatting with the AI Assistant about real-time portfolio risks and news.*

![Portfolio & Risk Expanders](docs/screenshot2.png)
*Caption: Detailed portfolio holdings, P&L, and concentration risk analysis.*

---

## ✨ Key Features
- **Real-Time Broker Integration:** Fetches live holdings and P&L directly from ICICI Breeze Connect.
- **Local AI Reasoning:** Uses Ollama (`llama3.2`) for completely private, on-device inference.
- **Parallel Graph Architecture:** Utilizes LangGraph for concurrent data fetching (News, Risk, Portfolio) to minimize latency.
- **Long-Term Memory:** Integrates **Mem0** and **Qdrant** to remember user preferences across sessions.
- **Smart M&A Scanner:** Automatically scans financial news for relevant Mergers & Acquisitions impacting your specific holdings.

---

## 🏗️ Architecture (LangGraph DAG)

The application uses a Directed Acyclic Graph (DAG) to run independent tasks in parallel before converging at the LLM for reasoning.

```text
                             ┌──────────────────────┐
                             │    🧑 User Query     │
                             │     (web/app.py)     │
                             └──────────┬───────────┘
                                        │
                 ┌──────────────────────┴──────────────────────┐
                 ▼                                             ▼
       ┌───────────────────┐                         ┌───────────────────┐
       │ 🧠 memory_fetch   │                         │   📊 portfolio    │
       │ (agents/memory.py)│                         │(agents/portfolio) │
       │  Retrieves past   │                         │ Fetches holdings  │
       │   preferences     │                         │ from ICICI Breeze │
       └─────────┬─────────┘                         └─────────┬─────────┘
                 │                                             │
                 │                           ┌─────────────────┴─────────────────┐
                 │                           ▼                                   ▼
                 │                 ┌───────────────────┐               ┌───────────────────┐
                 │                 │      📰 news      │               │      ⚠️ risk     │
                 │                 │ (agents/news.py)  │               │ (agents/risk.py)  │
                 │                 │  M&A + news scan  │               │ Concentration %   │
                 │                 └─────────┬─────────┘               └─────────┬─────────┘
                 │                           │                                   │
                 └───────────────────────────┼───────────────────────────────────┘
                                             ▼
                                   ┌───────────────────┐
                                   │      🤖 llm       │
                                   │ (llm_service.py)  │
                                   │  Builds prompt &  │
                                   │  generates answer │
                                   └─────────┬─────────┘
                                             ▼
                                   ┌───────────────────┐
                                   │  💾 memory_store  │
                                   │ (agents/memory.py)│
                                   │  Saves context    │
                                   └─────────┬─────────┘
                                             ▼
                                   ┌──────────────────────┐
                                   │   ✅ Final Answer    │
                                   │    (Streamlit UI)    │
                                   └──────────────────────┘
```

---

## 🛠️ Tech Stack
* **Orchestration:** LangGraph, LangChain
* **LLM Engine:** Ollama (Local)
* **Memory/Vector DB:** Mem0, Qdrant (Local)
* **Frontend:** Streamlit
* **APIs:** ICICI Breeze Connect API, NewsData.io

---

## 🚀 Getting Started

### Prerequisites
1. **Python 3.10+**
2. **Ollama**: Install [Ollama](https://ollama.com/) and pull the required model:
   ```bash
   ollama pull llama3.2
   ```
3. **ICICI Breeze API**: You need an active ICICI Direct developer account and API keys.

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/ai-portfolio-copilot.git
   cd ai-portfolio-copilot
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Environment Variables:**
   Create a `.env` file in the root directory. **Never commit this file to GitHub.**

   ```ini
   # ICICI Breeze API Keys
   BREEZE_API_KEY="your_breeze_api_key"
   BREEZE_SECRET_KEY="your_breeze_secret_key"
   BREEZE_SESSION_TOKEN="your_daily_session_token"  # Note: This must be updated daily

   # News API
   NEWSDATA_API_KEY="your_newsdata_io_key"
   ```

### Running the App

Start the Streamlit dashboard:
```bash
streamlit run web/app.py
```

---

## 📁 Project Structure

```
ai-portfolio-copilot/
│
├── app/
│   ├── agents/
│   │   ├── memory.py         # memory_fetch and memory_store nodes
│   │   ├── portfolio.py      # portfolio node
│   │   ├── news.py           # news node
│   │   └── risk.py           # risk node
│   ├── services/
│   │   ├── breeze_service.py # ICICI Breeze API integration
│   │   ├── news_service.py   # NewsData.io integration
│   │   ├── llm_service.py    # Ollama LLM integration
│   │   └── memory_service.py # Mem0 + Qdrant integration
│   ├── graph.py              # LangGraph DAG definition
│   └── state.py              # AppState TypedDict
│
├── app_config/
│   └── settings.py           # Loads all env variables
│
├── web/
│   └── app.py                # Streamlit frontend
│
├── docs/
│   ├── screenshot1.png       # App screenshot 1
│   └── screenshot2.png       # App screenshot 2
│
├── .env.example              # Template for environment variables
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚠️ Disclaimer
**This project is for educational and experimental purposes only.** The AI-generated insights do not constitute financial advice. Always do your own research or consult a certified financial advisor before making investment decisions.
