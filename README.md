# Government Scheme Assistant 🇮🇳

A Python-based AI application that helps users discover relevant Indian government schemes based on their personal information, needs, and eligibility criteria.

The application combines **Google Gemini, LangGraph, rule-based eligibility checking, and PostgreSQL with pgvector** to provide personalized scheme recommendations and application guidance.

## 🚀 Live Demo

**Streamlit App:** [[Add your deployed Streamlit URL here](https://streamsathi.streamlit.app/)]

## ✨ Features

- **Scheme Discovery:** Retrieves relevant government schemes based on user queries.
- **AI-Powered Profile Extraction:** Uses Google Gemini to extract structured user information.
- **Rule-Based Eligibility Checking:** Evaluates user profiles using implemented eligibility conditions.
- **OCR-Based Document Processing:** Extracts information from uploaded documents using OCR.
- **Application Guidance:** Provides information about required documents, application steps, and official links.
- **Multi-Agent Workflow:** Uses LangGraph to coordinate scheme discovery, eligibility checking, and application guidance.
- **Vector Search:** Uses Hugging Face embeddings and pgvector for semantic scheme retrieval.
- **Streamlit Interface:** Provides an interactive web interface.

## 🐳 Docker Database Commands

The project uses Docker to run PostgreSQL with the pgvector extension for local development.

### Check running containers

```bash
docker ps
```

### Access the Government Scheme Assistant database

```bash
docker exec -it scheme-pgvector psql -U scheme_user -d scheme_assistant
```

### List database tables

Run inside the PostgreSQL prompt:

```sql
\dt
```

### View stored scheme vectors

```sql
SELECT * FROM data_government_scheme_vectors LIMIT 10;
```

### Count stored vector records

```sql
SELECT COUNT(*) FROM data_government_scheme_vectors;
```

### Exit PostgreSQL

```sql
\q
```

**Note:** The local Docker container is named `scheme-pgvector` and uses host port `5434`. The deployed application uses Neon PostgreSQL.


## 🛠️ Tech Stack

- Python
- Streamlit
- LangGraph
- Google Gemini API
- Hugging Face Sentence Transformers
- LlamaIndex
- PostgreSQL
- pgvector
- Pandas / CSV
- python-dotenv

## 📂 Project Structure

| File | Description |
|---|---|
| `streamlit_app.py` | Main Streamlit application |
| `graph_workflow.py` | LangGraph workflow |
| `discovery_agent.py` | Finds relevant government schemes |
| `eligibility.py` | Applies rule-based eligibility checks |
| `application_agent.py` | Provides application guidance |
| `llm.py` | Gemini-powered profile extraction |
| `rag_pgvector.py` | Vector database indexing and retrieval |
| `index_neon.py` | Indexes scheme data into the hosted Neon database |
| `government_schemes.csv` | Government scheme dataset |
| `orchestrator.py` | Coordinates the application workflow |

## ⚙️ Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/Ayush1889/government-scheme-project.git
cd government-scheme-project
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
GEMINI_API_KEY=your_gemini_api_key

POSTGRES_HOST=localhost
POSTGRES_PORT=5434
POSTGRES_DB=scheme_assistant
POSTGRES_USER=scheme_user
POSTGRES_PASSWORD=your_database_password
```

For local development, PostgreSQL with the pgvector extension must be running.

**Never commit your `.env` file or expose API keys and database passwords.**

### 5. Run the application

```bash
streamlit run streamlit_app.py
```

The application will open in your browser.

## 🗄️ Database and Vector Indexing

The project uses PostgreSQL with pgvector to store and retrieve scheme embeddings.

To index the scheme dataset into the configured database:

```bash
python index_neon.py
```

Run this when the database needs to be populated or the scheme dataset has been updated.

## ☁️ Deployment

The application is deployed using **Streamlit Community Cloud**.

The deployed application uses:

- Streamlit Community Cloud for hosting
- Neon PostgreSQL for the hosted database
- pgvector for vector similarity search
- Streamlit Secrets for API keys and database credentials

## 🔄 How It Works

1. The user submits a query describing their needs.
2. Gemini extracts relevant profile information.
3. The Discovery Agent retrieves matching schemes using vector search.
4. The Eligibility Agent checks the profile against implemented rules.
5. The Application Agent provides application-related guidance.
6. LangGraph coordinates the workflow and returns the results through the Streamlit interface.

## ⚠️ Limitations

- Scheme recommendations depend on the available dataset.
- Eligibility results depend on the implemented rules and may require additional document verification.
- Vector similarity scores represent relevance, not guaranteed eligibility.
- The application provides guidance and does not submit government applications on behalf of users.
- Users should verify scheme details and eligibility through official government websites.

## 🔮 Future Improvements

- Expand the government scheme dataset.
- Improve eligibility rule coverage.
- Enhance OCR-based document information extraction.
- Add user authentication and profile management.
- Improve evaluation and testing of recommendations.


## 👨‍💻 Author

**Ayush Jaiswal**

GitHub: [Ayush1889](https://github.com/Ayush1889)
