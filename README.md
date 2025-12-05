# csv-data-analyst-agent
An intelligent agent designed for ingesting, processing, and analyzing structured data provided in CSV format. It automates common data analysis tasks, identifies key trends, and generates actionable insights and summaries from the datasets.


CCSV Data Analyst Agent

This project provides a web-based client for interacting with a Python/Flask backend that uses the Gemini API to analyze large CSV files. The front-end client uses HTML and JavaScript to upload files via FormData, and the backend handles the secure API calls and file processing, including logic to send only a small, relevant sample of a large CSV to the Gemini model.

Features

Large File Support: The backend is configured to handle large CSV files (up to 150MB).

Auditable Transparency: The agent provides step-by-step transparency on the analysis process, allowing data scientists to verify the logic and data sampling decisions.

Intelligent Analysis: The Python backend preprocesses the CSV, providing the Gemini model with schema information and a data sample to perform complex analysis based on a user prompt.

Responsive UI: A simple, responsive user interface built with HTML, JavaScript, and Tailwind CSS.

Retry Logic: Robust network handling using exponential backoff on the client side.

Prerequisites

To run this application, you must have the following installed:

Python 3.8+

pip (Python package installer)

A Gemini API Key

Setup and Running

Follow these steps to get the application running locally.

Step 1: Set up the Python Backend

The backend is responsible for receiving the uploaded file, interacting with the Gemini API, and performing the data analysis.

Install Required Libraries:
You will need Flask for the web server, google-genai for the Gemini API calls, and pandas for handling CSV data.

pip install Flask google-genai pandas

Set Your API Key:
The Python backend must be able to access your Gemini API key. It is highly recommended to set it as an environment variable.

Linux/macOS:

export GEMINI_API_KEY="YOUR_API_KEY"

Windows (Command Prompt):

set GEMINI_API_KEY="YOUR_API_KEY"

Windows (PowerShell):

$env:GEMINI_API_KEY="YOUR_API_KEY"

Replace "YOUR_API_KEY" with your actual key.

Run the Flask Server:
Assuming your Python backend code is saved as backend_api.py, run it from your terminal:

python backend_api.py

The server should start on http://127.0.0.1:5000.

Step 2: Access the HTML Client

The client is a single HTML file (index.html) that interacts with the running Python backend.

Open index.html:
Simply open the index.html file in any modern web browser.

Use the Analyst:

Step 1: Click the file input to upload your CSV file (up to 150MB).

Step 2: Enter a detailed analysis prompt (e.g., "Summarize the key trends in monthly sales and identify the top 3 best-selling products.").

Step 3: Click Analyze CSV.

The client will upload the file, the server will process it, and the resulting analysis from the Gemini model will appear in the Analysis Result section.

Backend Interaction Details

The HTML client is configured to send the file and the prompt to the Flask server at the /analyze endpoint using the multipart/form-data format.

Endpoint: http://127.0.0.1:5000/analyze

Method: POST

Payload: FormData containing csv_file (the uploaded file) and prompt (the analysis query).

The Python code on the server handles the temporary storage and intelligent sampling of the large CSV before passing the contextual data to the Gemini model for analysis