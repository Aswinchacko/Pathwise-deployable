# PathWise - Project Documentation

## 1. Project Overview
**PathWise** is a comprehensive, AI-powered Personalized Learning & Roadmap Engine designed to guide users through their educational and career journeys. Unlike static learning platforms, PathWise leverages advanced Artificial Intelligence to create dynamic, personalized learning paths, recommend real-world projects, connect users with mentors, and provide intelligent assistance.

The system is built as a suite of **Microservices**, ensuring scalability, modularity, and maintainability. Each component handles a specific domain of the application, communicating via RESTful APIs.

### Key Value Propositions
*   **Personalized Roadmaps:** AI-driven generation of learning paths based on user goals (e.g., "I want to be a Full Stack Developer").
*   **Real-World Project Recommendations:** Suggests projects that match the user's current skill level and career aims.
*   **Intelligent Resume Parsing:** Extracts skills and experience from resumes to tailor recommendations.
*   **Mentor Matching:** Scrapes and finds real LinkedIn professionals relevant to the user's learning path.
*   **Micro-Learning:** Breaks down complex topics into bite-sized, gamified learning modules.
*   **AI Chatbot:** A sophisticated "ChatGPT-like" assistant specialized in technical queries.

---

## 2. System Architecture
PathWise utilizes a Modern Microservices Architecture.

*   **Frontend:** React (Vite) Single Page Application.
*   **Backend:** Collection of Python (FastAPI/Flask) and Node.js services.
*   **Database:** MongoDB (primary storage for roadmaps, users, chats).
*   **AI Models:** Groq (Llama 3.3 70B, Mixtral-8x7b), Custom NLP models, NetworkX Graphs.

### Service Ecosystem
| Service Name | Port | Tech Stack | Description |
| :--- | :--- | :--- | :--- |
| **Dashboard (Frontend)** | 5173 | React, Vite | Main User Interface. |
| **Roadmap API** | 8000 | Python, FastAPI | Dataset-based roadmap generation & retrieval. |
| **Resume Parser** | 8005 | Python, FastAPI | Extracts data from PDF/DOCX resumes. |
| **Project Recommendation** | 5003 | Python, Flask | AI-driven project suggestions. |
| **AI Learning Path** | 8003 | Python, FastAPI | Graph-based dynamic path generation. |
| **Chatbot Service** | 8004 | Python, FastAPI | General purpose AI assistant. |
| **Mentor Service** | 8004* | Python, FastAPI | LinkedIn scraper for mentorship. |
| **Micro-Learning** | 8006 | Python, FastAPI | Gamified content delivery. |

*(Note: Chatbot and Mentor services may share configuration/ports in development environments, typically running one at a time or configured to different ports in production)*

---

## 3. Module Details & Algorithms

### 3.1. Roadmap Generation Module
*   **Purpose:** The core engine that maps out the user's journey. It matches user goals to a curated database of high-quality roadmaps.
*   **Files:** `roadmap_api/main.py`, `learning_path_service/knowledge_graph.py`
*   **Key Algorithms:**
    *   **Weighted Scoring System:** Matches user inputs against roadmap database using:
        *   Exact Goal Match (100 points)
        *   Semantic Similarity (Word Overlap/Jaccard Index)
        *   Domain Matching (Web, Data, Mobile, etc.)
        *   Keyword Category Matching (Specific tech stacks)
    *   **Graph-Based Pathfinding (Learning Path Service):**
        *   **NetworkX:** Models skills as nodes and prerequisites as edges.
        *   **Dijkstra’s Algorithm:** Finds the optimal learning path through the skill graph.
        *   **Topological Sort:** Ensures prerequisites are learned in the correct order.

### 3.2. Resume Parser Module
*   **Purpose:** Analyzes user resumes to understand their current standing, allowing the system to skip known topics or suggest advanced projects.
*   **Files:** `resume_parser/main.py`
*   **Key Algorithms:**
    *   **Pattern Recognition (Regex):** Complex Regular Expressions are used to identify:
        *   **Contact Info:** Email, Phone, LinkedIn URLs.
        *   **Sections:** Experience, Education, Skills, Projects blocks.
        *   **Dates:** Parsing various date formats to calculate experience duration.
    *   **Text Extraction:** Uses `PyPDF2` for PDFs and `python-docx` for Word documents to extract raw text before processing.
    *   **Heuristic Validation:** Scoring system to verify if uploaded documents are valid resumes based on keyword density and structure.

### 3.3. Project Recommendation Module
*   **Purpose:** Recommends practical projects to build portfolios.
*   **Files:** `project_recommendation_service/main.py`
*   **Key Algorithms:**
    *   **Dual-Engine Architecture:**
        1.  **AI Engine:** Uses **Groq API (Mixtral-8x7b)** to generate context-aware project ideas based on the user's "Aim".
        2.  **Rule-Based Fallback:** If AI is unavailable, uses NLP keyword matching against a predefined database of projects.

### 3.4. AI Chatbot Module
*   **Purpose:** Provides instant help for coding questions, explanations, and career advice.
*   **Files:** `chatbot_service/main.py`
*   **Key Algorithms:**
    *   **LLM Integration:** Connects to **Groq's Llama 3.3 70B** model.
    *   **Context Management:** Maintains a sliding window of the last 10 user interactions to ensure the AI understands the conversation flow.
    *   **In-Memory/MongoDB Fallback:** Hybrid storage to ensure chat history is preserved but capable of functioning temporarily without a database.

### 3.5. Mentor Recommendation Module
*   **Purpose:** Finds real-world professionals for mentorship.
*   **Files:** `mentor_recommendation_service/advanced_scraper.py`
*   **Key Algorithms:**
    *   **Multi-Engine Search:** Queries Google and Bing using "site:linkedin.com/in" patterns combined with specific skillset keywords.
    *   **Smart Scraping:** robust HTML parsing (BeautifulSoup/Playwright) to extract Name, Role, Company, and Location.
    *   **Rate Limiting & Fallback:** Implements random delays to avoid blocking and falls back to a "Mock" database if scraping is blocked, ensuring 100% uptime.

### 3.6. Gamified Micro-Learning Module
*   **Purpose:** Serves bites-sized content.
*   **Key Logic:** Breaks down roadmap "Milestones" into smaller "Topics" (Initialize Structure) to track granular progress.

---

## 4. Frontend Application (Dashboard)
The user interface is a modern, responsive React application.
*   **Tech Stack:** React 19, Vite 7.
*   **Styling:** Custom CSS, Framer Motion for animations (smooth transitions, loading states).
*   **Key Components:**
    *   `Dashboard.jsx`: Central hub.
    *   `Roadmap.jsx`: Visualizes the learning path (Nodes/Edges).
    *   `ResumeParser.jsx`: Drag-and-drop resume upload interface.
    *   `Chatbot.jsx`: Real-time chat interface.

---

## 5. Deployment & Tools
*   **Startup Scripts:** Windows Batch files (`start_complete_system.bat`, etc.) automate the launch of all microservices.
*   **Environment Management:** Uses `.env` files for secure API key and database configuration.
*   **Containerization:** Docker support (Dockerfile, docker-compose) available for production deployment.

---

*Verified for Project Review - February 04, 2026*
