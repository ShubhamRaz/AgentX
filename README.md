
# 💬 AgentX-v1 — Local Chatbot using Ollama + Streamlit

**AgentX-v1** is a lightweight, privacy-friendly local chatbot built with **Streamlit** and powered by **Ollama** models like `deepseek-r1:1.5b`.
It supports multiple chat sessions, live response streaming, and even shows the model’s hidden *thought process* (using `<think>` tags).

---

## 🚀 Features

✅ **Multiple Chat Sessions** – Create, switch, and resume chats easily from the sidebar.
✅ **Live Streaming Output** – Watch the bot respond in real time.
✅ **Hidden Thought Display** – View the model’s internal reasoning in an expandable “🧠 Thoughts” section.
✅ **Local Privacy** – Works completely offline using Ollama — no external API calls.
✅ **Clean Math Rendering** – Converts LaTeX-style symbols (like `\frac`, `\times`, etc.) into readable Unicode.
✅ **Session Persistence** – Each chat session is uniquely saved with timestamps.

---

## 🧠 How It Works

1. **Frontend** – Streamlit provides a simple and elegant web interface.
2. **Backend** – Ollama runs a local model (like `deepseek-r1:1.5b`) via the REST API endpoint `http://localhost:11434/api/generate`.
3. **Streaming Responses** – The chatbot listens to a streaming response from Ollama and renders each chunk live.
4. **Session Management** – Chats are stored in `st.session_state`, including both visible messages and hidden thoughts.

---

## ⚙️ Installation

### 1️⃣ Install Ollama

Download and install Ollama from the [official website](https://ollama.ai/).

### 2️⃣ Pull a model

```bash
ollama pull deepseek-r1:1.5b
```

You can replace this with any compatible model (like `llama3`, `mistral`, etc.).

### 3️⃣ Install dependencies

```bash
pip install streamlit requests
```

---

## 🧩 Run the App

Save the code as `app.py`, then start the Streamlit server:

```bash
streamlit run app.py
```

Make sure Ollama is running in the background (it starts automatically when you run a model).

Then open the app in your browser at:
👉 [http://localhost:8501](http://localhost:8501)

---

## 💡 Usage

1. Type your message in the chat input at the bottom.
2. The chatbot will stream its answer live.
3. Click on **🧠 Model’s Thought Process** to see what the model “thought” before answering.
4. Start a new chat or revisit old ones using the sidebar.

---

## 🧹 Code Structure

| Section                    | Purpose                                                                   |
| -------------------------- | ------------------------------------------------------------------------- |
| **Session Initialization** | Manages active and stored chats using `st.session_state`.                 |
| **Sidebar**                | Handles new chat creation and session switching.                          |
| **clean_math_symbols()**   | Cleans LaTeX/markdown math formatting.                                    |
| **display_blocks()**       | Displays text blocks neatly.                                              |
| **Streaming Logic**        | Receives real-time response chunks from Ollama’s `/generate` API.         |
| **Chat Storage**           | Saves each chat’s messages and timestamps persistently in session memory. |

---

## 🧑‍💻 Example Models to Try

You can experiment with any model available in Ollama:

```bash
ollama pull llama3
ollama pull mistral
ollama pull phi3
```

Then change this line in your code:

```python
json={"model": "llama3", "prompt": user_input, "stream": True}
```

---

## 🧾 Example Output

**You:** What is quantum computing?
**AgentX-v1:** Quantum computing is a type of computation that leverages the principles of quantum mechanics to process information in ways that classical computers cannot...

*(Optional “🧠 Thoughts” section shows the model’s internal reasoning.)*

---

## 🧠 Author

**👤 Shubham Raj**
Built with ❤️ using Python, Streamlit, and Ollama.

---

## 📜 License

This project is open-source under the **MIT License** — feel free to modify and improve it.

