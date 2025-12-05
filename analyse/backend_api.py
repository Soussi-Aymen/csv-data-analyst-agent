import os
import json
import tempfile
import shutil
from dotenv import load_dotenv
from os.path import join, dirname
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
from google.genai import Client, types
from google.genai.errors import APIError

# --- Environment Setup (Reading the .env file) ---

# This script is located in /analyse, but the .env file is in the root directory (one level up).
# We use os.path functions to reliably find the .env file relative to this script.
dotenv_path = join(dirname(dirname(__file__)), '.env')
load_dotenv(dotenv_path)

# Retrieve the key from the environment, which was just populated by load_dotenv()
API_KEY = os.getenv('GEMINI_API_KEY')

# --- Flask & Gemini Client Initialization ---
app = Flask(__name__)
# Enable CORS for the frontend running on a different port/location
CORS(app) 

# Initialize the Gemini Client, explicitly passing the loaded API key.
client = None
try:
    if not API_KEY:
        raise ValueError("GEMINI_API_KEY is missing. Check your .env file and setup.")
    
    # Initialize the client with the securely loaded key
    client = Client(api_key=API_KEY)
    print("Gemini Client Initialized successfully from .env file.")
except Exception as e:
    print(f"Error initializing Gemini Client: {e}")
    print("FATAL: Cannot start API without a valid key.")


@app.route('/analyze', methods=['POST'])
def analyze_csv():
    """
    Receives a large CSV file upload (multipart/form-data) and a prompt.
    The file content is stored temporarily, only a sample is sent to the LLM,
    and the full file is cleaned up afterward.
    """
    if client is None:
         return jsonify({"error": "Server is not configured. API Key is missing or invalid."}), 503

    # Ensure the request contains the expected form data keys
    if 'csv_file' not in request.files or 'prompt' not in request.form:
        return jsonify({"error": "Missing CSV file or analysis prompt in the form data. Use 'csv_file' and 'prompt' keys."}), 400

    csv_file = request.files['csv_file']
    user_prompt = request.form.get('prompt', 'Analyze the data.')

    if csv_file.filename == '':
        return jsonify({"error": "No selected file."}), 400

    temp_dir = None
    csv_sample = ""
    
    try:
        # 1. Securely save the uploaded file to a temporary directory
        temp_dir = tempfile.mkdtemp()
        filename = secure_filename(csv_file.filename)
        temp_filepath = os.path.join(temp_dir, filename)
        
        # Save the file stream to the temporary location
        csv_file.save(temp_filepath)
        print(f"File saved temporarily to: {temp_filepath}")

        # 2. Read only a sample (e.g., first 10KB) from the saved file for LLM context
        # Use 'errors=ignore' to handle potential encoding issues in large files gracefully
        with open(temp_filepath, 'r', encoding='utf-8', errors='ignore') as f:
            csv_sample = f.read(10000)
            
        if not csv_sample:
            return jsonify({"error": "File is empty or could not be read."}), 400
        
        # 3. Construct System Instruction
        system_instruction = f"""
        You are an expert Data Analyst and a specialized LangChain CSV Agent. 
        Your primary goal is to analyze the provided CSV data and answer the 
        user's question accurately and concisely.

        A large CSV file (up to 150MB) was uploaded and is available on the server.
        You must infer the schema and analysis steps ONLY from the provided sample below. 
        Do not try to process all 150MB of data.

        Follow these steps:
        1. Analyze the structure (columns, data types) from the CSV sample.
        2. Determine the most effective Pandas/Python code required to answer 
           the user's question, assuming the full file is available for execution 
           (e.g., using pandas.read_csv('uploaded_file.csv')).
        3. **Crucially**, provide the final answer as clear, narrative text, 
           and then enclose the required Python/Pandas code in a separate, 
           fenced code block starting with ````python.

        Answer must be derived ONLY from the provided data structure and be 
        directly relevant to the user's prompt.
        
        CSV Data Sample (First 10,000 characters):
        ---
        {csv_sample}
        ---
        """
        
        # 4. Call the Gemini API
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction
            )
        )

        # 5. Return the model's text response to the frontend
        return jsonify({"result": response.text})

    except APIError as e:
        print(f"Gemini API Error: {e}")
        return jsonify({"error": f"An error occurred during API call: {e}"}), 500
    except Exception as e:
        print(f"Server Error: {e}")
        return jsonify({"error": f"An unexpected server error occurred: {e}"}), 500
    finally:
        # 6. Clean up the temporary directory and its contents
        if temp_dir and os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
            print(f"Cleaned up temporary directory: {temp_dir}")


if __name__ == '__main__':
    # Flask default max file size is 16MB. We must increase this 
    # to handle files up to 150MB (157,286,400 bytes).
    app.config['MAX_CONTENT_LENGTH'] = 157286400 

    # Run the server on the default port
    if client is not None:
        print("Starting Flask server on [http://127.0.0.1:5000](http://127.0.0.1:5000)")
        print("Press Ctrl+C to stop.")
        app.run(debug=os.getenv('FLASK_DEBUG') == 'True')
    else:
        print("Server startup aborted due to configuration error.")