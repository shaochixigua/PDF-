# PDF Processing Backend

## Project Setup

### 1. Create Conda Environment
```bash
conda create -n trae python=3.9
conda activate trae
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure API Keys (Optional)
Edit `config.json` to add your API keys for enhanced functionality:
```json
{
  "api_keys": {
    "openai": "your_openai_api_key",
    "other_api": "your_other_api_key"
  }
}
```

### 4. Start the Server
```bash
python app.py
```

## API Endpoints

### POST /upload
- **Description**: Upload PDF file for processing
- **Form Data**: `file` (PDF file)
- **Response**: JSON with extracted text, keywords, and summary

### POST /generate-ppt
- **Description**: Generate PPT from processed PDF
- **Request Body**: JSON with `text`, `keywords`, and `summary`
- **Response**: PPT file download

## Configuration

The `config.json` file contains various settings:
- `upload_settings`: File upload limits and allowed extensions
- `api_settings`: API endpoints and parameters
- `extraction_params`: PDF extraction and processing parameters

## Troubleshooting

- **PDF Extraction Issues**: Try adjusting `extraction_params` in config.json
- **API Key Errors**: Ensure valid API keys are configured
- **CORS Issues**: The server is configured to allow all origins (adjust in app.py if needed)