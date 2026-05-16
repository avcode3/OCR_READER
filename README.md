# PDF Chat Application

A web application that allows users to upload PDF files and ask questions about their content. It integrates Ollama and Langchain (PyPDFLoader) to process and query the uploaded PDFs.

## Tech Stack

*   **Backend:** Django (Python)
*   **Frontend:** Pure Bootstrap (HTML/CSS/JS)
*   **AI/LLM Integration:** Ollama, Langchain

## Setup Instructions

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd <repository_name>
    ```

2.  **Install dependencies:**
    Ensure you have Python installed, then run:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Environment Variables:**
    Create a `.env` file in the root directory and add the required environment variables:
    ```env
    OLLAMA_KEY=your_ollama_api_key_here
    ```

4.  **Database Migrations:**
    Apply the database migrations to set up your SQLite database:
    ```bash
    python manage.py migrate
    ```

5.  **Run the Server:**
    Start the Django development server:
    ```bash
    python manage.py runserver
    ```

## Testing

Testing is performed using Django's built-in testing framework. To run the tests, use the following command:

```bash
python manage.py test
```
