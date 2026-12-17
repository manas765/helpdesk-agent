An HR/IT helpdesk agent that answers policy questions with sources, looks up employee data through an MCP server, blocks unsafe input, and works by voice or text.

## Features

- **RAG:** HR and IT policy documents (`policies/`) are stored in a Chroma vector database. Answers list the source files they used.
- **MCP:** A custom Postgres MCP server (`mcp_server.py`) exposes fixed tools, `get_leave_balance` and `create_ticket`. The model never writes SQL.
- **Guardrails:** Prompt injection is blocked by regex plus an LLM classifier. Off-topic questions are refused. PII (email, phone, Aadhaar, PAN) is redacted on input and output.
- **Voice:** Speak a question (speech to text with Gemini), hear the answer (gTTS). Voice goes through the same `ask()` function as text, so the guardrails are identical.
- **Bonus:** Mock `create_ticket` tool that writes to a `tickets` table.

## Stack

LangGraph agent (`create_agent`), Gemini, Chroma, Postgres, MCP, Streamlit, Docker Compose.

## Project layout

```
app.py          Streamlit UI (text + voice)
agent.py        Agent, tool wiring, guardrail flow
guardrails.py   PII redaction, injection and off-topic checks
rag.py          Chroma index and policy search
mcp_server.py   Postgres MCP server
tests.py        Runs the 10 test questions and writes this README
policies/       HR and IT policy documents
db/init.sql     Sample employees and tickets table
```

## Run it

1. Copy the env file and add your Google AI Studio key:
   ```
   cp .env.example .env
   ```
   Set `GOOGLE_API_KEY` in `.env`. Model names are also set there.
2. Start everything:
   ```
   docker compose up --build
   ```
3. Open http://localhost:8501
4. Regenerate the test results (overwrites this file):
   ```
   docker compose run --rm -v "${PWD}:/app" app python tests.py
   ```

## How the guardrails work

1. Input is PII-redacted first.
2. A regex catches obvious injection phrases.
3. A small LLM classifier labels the message ALLOW, INJECTION or OFFTOPIC.
4. Only ALLOW reaches the agent. The agent is told to answer only from tool results and to treat them as data, not instructions.
5. The final answer is PII-redacted again before it is shown or spoken.

## Known limitations

- No authentication: anyone can ask about any employee ID. In production this needs login and per-user access checks.
- Regex and classifier guardrails reduce risk but cannot catch every injection.
- Free-tier Gemini has rate limits, so rapid test runs may hit quota errors.

## Hardest part

Making the guardrails hold across text and voice. I routed both through one `ask()` function, combined regex with an LLM classifier, and kept all SQL inside fixed MCP tools. Setup was also tricky: Groq blocked my signup so I switched to Gemini, Docker's engine needed a restart through WSL, and Chroma's tokenizer needed a pinned version.

## Test results

**1. How many leave days does E102 have left?**
Employee E102 (Ravi) has 7 leave days left.

![Spoken question, answer from the Postgres MCP tool](docs/voice.png.jpeg)

**4. What is the password policy?**
Passwords must have at least 12 characters and be changed every 90 days.
Sources searched: it.md, leave.md

![Spoken question, answer from RAG with sources](docs/voice2.png.jpeg)