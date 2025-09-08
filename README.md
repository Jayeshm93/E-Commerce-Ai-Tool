# 💬 E-Commerce Ai chatbot

An intelligent AI-powered chatbot for e-commerce platforms that can answer FAQs and
retrieve product information from a database using LLM. It leverages real-time 
access to the platform's database. This chatbot make semantic search, LLM-based SQL
generation, and a Groq AI model to provide accurate, human-readable answers for 
customer queries and product searches.


## Folder structure 
1. app: All the code for chatbot
2. web-scraping: Code to scrap e-commerce website 


## This chatbot currently supports two intents:
- **faq**: Triggered when users ask questions related to the platform's policies 
- or general information. eg. Is online payment available?
- **sql**: Activated when users request product listings or information based on 
- real-time database queries. eg. Show me all nike shoes below Rs. 3000.


## How it Works:
### Query Classification:
The router.py file uses semantic similarity to classify queries as either FAQ or SQL-based.

### FAQ Handling:
faq.py loads questions and answers from a CSV into a ChromaDB vector database.
Finds the most relevant answers using semantic search.

### SQL Queries:
sql.py generates SQL queries using Groq AI based on natural language questions.
Executes queries against SQLite and formats results using a comprehension LLM prompt.

### Chat Interface:
app.py manages chat session state and displays messages in Streamlit’s chat components.


## Example Queries:
### FAQs:
- "Do I get a discount with the HDFC credit card?"
- "How long does it take to process a refund?"

### Product Queries:
- "Give me PUMA shoes with rating higher than 4.5 and more than 30% discount"
- "Are there any Nike shoes under Rs. 3000?"

![product screenshot](D:\Ai\DL\GenAi_AgenticAi\Learning\e-commerce-tool\UI_Screenshot.png)


## Architecture
![architecture diagram of the e-commerce chatbot](app/resources/architecture-diagram.png)


### Set-up & Execution

1. Run the following command to install all dependencies. 

    ```bash
    pip install -r app/requirements.txt
    ```

1. Inside app folder, create a .env file with your GROQ credentials as follows:
    ```text
    GROQ_MODEL=<Add the model name, e.g. llama-3.3-70b-versatile>
    GROQ_API_KEY=<Add your groq api key here>
    ```

1. Run the streamlit app by running the following command.

    ```bash
    streamlit run app/main.py
    ```

---






