```markdown
# DSTI RAGBot API Documentation

Base URL: `http://localhost:1997`

## Endpoints

### `GET /`
- Description: Health check / welcome message.
- Response:
  - `200`
  - Body:
    ```json
    {
      "message": "Welcome to the DSTI RAGBot API v0.0.0"
    }
    ```

### `GET /bots`
- Description: List all bots.
- Response:
  - `200`
  - Body:
    ```json
    {
      "success": true,
      "bots": [...]
    }
    ```

### `GET /bots/<bot_id>`
- Description: Get a single bot by ID.
- Response:
  - `200` on success
  - `404` if not found
- Body:
  - Success:
    ```json
    {
      "success": true,
      "bot": { ... }
    }
    ```
  - Error:
    ```json
    {
      "success": false,
      "error": "Bot not found"
    }
    ```

### `POST /bots`
- Description: Create a new bot.
- Request JSON:
  ```json
  {
    "id": "...",
    "name": "...",
    "description": "...",
    "accentColor": "...",
    "logoDataURL": "..."
  }
  ```
- Response:
  - `201` on success
  - `400` if JSON body is missing
  - `500` on server error

### `PUT /bots/<bot_id>`
- Description: Update an existing bot.
- Request JSON (fields optional):
  ```json
  {
    "name": "...",
    "description": "...",
    "accentColor": "...",
    "logoDataURL": "..."
  }
  ```
- Response:
  - `200` on success
  - `400` if JSON body is missing
  - `404` if bot not found
  - `500` on server error

### `DELETE /bots/<bot_id>`
- Description: Delete a bot by ID.
- Response:
  - `200` on success
  - `404` if bot not found
  - `500` on server error

### `POST /bots/<bot_id>/activate`
- Description: Activate a bot.
- Response:
  - `200` on success
  - `404` if bot not found
  - `500` on server error

### `POST /bots/<bot_id>/deactivate`
- Description: Deactivate a bot.
- Response:
  - `200` on success
  - `404` if bot not found
  - `500` on server error

### `POST /upload`
- Description: Upload a PDF and ingest it for a bot.
- Request: `multipart/form-data`
  - `botID`: bot identifier
  - `file`: PDF file
- Response:
  - `200` on success
  - `400` if `botID` or file is missing
  - `500` if ingestion fails or server error
- Notes:
  - Uploaded files are stored in uploads
  - Metadata is appended to metadata.csv
  - The PDF is ingested with `ingest_pdf(filepath)`

### `DELETE /delete_embeddings`
- Description: Delete embeddings for all documents associated with a bot.
- Request JSON:
  ```json
  {
    "botID": "..."
  }
  ```
- Response:
  - `200` on success
  - `400` if no body or no documents found
  - `500` if delete action fails
- Notes:
  - Uses metadata.csv to find files for the bot
  - Calls `delete_embeddings_for_file(filename)` for each document

### `POST /converse`
- Description: Ask a question to the RAG bot.
- Request JSON:
  ```json
  {
    "question": "...",
    "botID": "...",
    "history": []
  }
  ```
- Response:
  - `200` on success
  - `400` if missing body or question
  - `500` on server error
- Notes:
  - Uses `get_documents_for_bot(botID)` to filter allowed files
  - Calls `rag_converse(question, history, allowed_files=...)`

## Notes
- `METADATA_FILE` is metadata.csv
- Uploaded PDFs are stored under uploads
- Bot logic is handled by `bot.bot`
- RAG ingestion and conversation are handled by `rag.ingestion` and `rag.conversation`
