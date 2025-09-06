# API Documentation

This document provides detailed information about all available API endpoints in the Text Analyzer Backend.

## Base URL

- Development: `http://localhost:8000`
- Production: `https://your-domain.com`

## Authentication

The API uses JWT (JSON Web Token) based authentication. Include the token in the Authorization header:

```
Authorization: Bearer YOUR_ACCESS_TOKEN
```

## Response Format

All responses follow a consistent format:

### Success Response
```json
{
  "data": {...},
  "status": "success"
}
```

### Error Response
```json
{
  "detail": "Error message",
  "status": "error"
}
```

## Endpoints

### Authentication Endpoints

#### POST /auth/register
Register a new user account.

**Request Body:**
```json
{
  "username": "string",
  "email": "user@example.com",
  "password": "string"
}
```

**Response (201 Created):**
```json
{
  "id": 1,
  "username": "testuser",
  "email": "user@example.com",
  "is_active": true,
  "created_at": "2023-12-01T10:00:00Z",
  "updated_at": null
}
```

**Errors:**
- `400 Bad Request`: Username or email already exists
- `422 Unprocessable Entity`: Invalid input data

#### POST /auth/login
Authenticate user and return access token.

**Request Body (form-data):**
```
username=testuser&password=testpassword
```

**Response (200 OK):**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

**Errors:**
- `401 Unauthorized`: Invalid credentials

### User Endpoints

#### GET /users/me
Get current user information.

**Headers:**
```
Authorization: Bearer YOUR_ACCESS_TOKEN
```

**Response (200 OK):**
```json
{
  "id": 1,
  "username": "testuser",
  "email": "user@example.com",
  "is_active": true,
  "created_at": "2023-12-01T10:00:00Z",
  "updated_at": null
}
```

#### PUT /users/me
Update current user information.

**Headers:**
```
Authorization: Bearer YOUR_ACCESS_TOKEN
```

**Request Body:**
```json
{
  "username": "newusername",
  "email": "newemail@example.com",
  "is_active": true
}
```

**Response (200 OK):**
```json
{
  "id": 1,
  "username": "newusername",
  "email": "newemail@example.com",
  "is_active": true,
  "created_at": "2023-12-01T10:00:00Z",
  "updated_at": "2023-12-02T10:00:00Z"
}
```

#### DELETE /users/me
Delete current user account.

**Headers:**
```
Authorization: Bearer YOUR_ACCESS_TOKEN
```

**Response (204 No Content)**

### Submission Endpoints

#### POST /submissions/
Create a new text submission with paragraphs.

**Headers:**
```
Authorization: Bearer YOUR_ACCESS_TOKEN
```

**Request Body:**
```json
{
  "title": "My Text Analysis",
  "paragraphs": [
    "The quick brown fox jumps over the lazy dog.",
    "A fox is a clever animal that lives in the forest.",
    "Brown foxes are known for their intelligence and adaptability."
  ]
}
```

**Response (201 Created):**
```json
{
  "id": 1,
  "user_id": 1,
  "title": "My Text Analysis",
  "word_count": 25,
  "created_at": "2023-12-01T10:00:00Z",
  "paragraphs": [
    {
      "id": 1,
      "submission_id": 1,
      "content": "The quick brown fox jumps over the lazy dog.",
      "word_count": 9,
      "order_index": 0,
      "created_at": "2023-12-01T10:00:00Z"
    },
    {
      "id": 2,
      "submission_id": 1,
      "content": "A fox is a clever animal that lives in the forest.",
      "word_count": 10,
      "order_index": 1,
      "created_at": "2023-12-01T10:00:00Z"
    },
    {
      "id": 3,
      "submission_id": 1,
      "content": "Brown foxes are known for their intelligence and adaptability.",
      "word_count": 9,
      "order_index": 2,
      "created_at": "2023-12-01T10:00:00Z"
    }
  ]
}
```

#### GET /submissions/
Get current user's submissions with pagination.

**Headers:**
```
Authorization: Bearer YOUR_ACCESS_TOKEN
```

**Query Parameters:**
- `page` (int, optional): Page number (default: 1)
- `size` (int, optional): Page size (default: 10, max: 100)

**Response (200 OK):**
```json
{
  "items": [
    {
      "id": 1,
      "user_id": 1,
      "title": "My Text Analysis",
      "word_count": 25,
      "created_at": "2023-12-01T10:00:00Z",
      "paragraphs": [...]
    }
  ],
  "total": 1,
  "page": 1,
  "size": 10,
  "pages": 1
}
```

#### GET /submissions/{submission_id}
Get a specific submission by ID.

**Headers:**
```
Authorization: Bearer YOUR_ACCESS_TOKEN
```

**Path Parameters:**
- `submission_id` (int): Submission ID

**Response (200 OK):**
```json
{
  "id": 1,
  "user_id": 1,
  "title": "My Text Analysis",
  "word_count": 25,
  "created_at": "2023-12-01T10:00:00Z",
  "paragraphs": [...]
}
```

**Errors:**
- `404 Not Found`: Submission not found or doesn't belong to user

#### PUT /submissions/{submission_id}
Update a submission's metadata.

**Headers:**
```
Authorization: Bearer YOUR_ACCESS_TOKEN
```

**Path Parameters:**
- `submission_id` (int): Submission ID

**Request Body:**
```json
{
  "title": "Updated Title"
}
```

**Response (200 OK):**
```json
{
  "id": 1,
  "user_id": 1,
  "title": "Updated Title",
  "word_count": 25,
  "created_at": "2023-12-01T10:00:00Z",
  "paragraphs": [...]
}
```

#### DELETE /submissions/{submission_id}
Delete a submission.

**Headers:**
```
Authorization: Bearer YOUR_ACCESS_TOKEN
```

**Path Parameters:**
- `submission_id` (int): Submission ID

**Response (204 No Content)**

### Word Analysis Endpoints

#### GET /analysis/search/{word}
Search for a word and return top paragraphs where it occurs most frequently.

**Headers:**
```
Authorization: Bearer YOUR_ACCESS_TOKEN
```

**Path Parameters:**
- `word` (string): Word to search for

**Query Parameters:**
- `limit` (int, optional): Number of results to return (default: 10, max: 50)

**Response (200 OK):**
```json
{
  "word": "fox",
  "total_frequency": 5,
  "results": [
    {
      "paragraph_id": 2,
      "submission_id": 1,
      "submission_title": "My Text Analysis",
      "paragraph_content": "A fox is a clever animal that lives in the forest.",
      "word_frequency": 2,
      "total_word_count": 10,
      "created_at": "2023-12-01T10:00:00Z",
      "relevance_score": 0.2
    },
    {
      "paragraph_id": 1,
      "submission_id": 1,
      "submission_title": "My Text Analysis",
      "paragraph_content": "The quick brown fox jumps over the lazy dog.",
      "word_frequency": 1,
      "total_word_count": 9,
      "created_at": "2023-12-01T10:00:00Z",
      "relevance_score": 0.1111
    }
  ],
  "total_results": 2
}
```

#### GET /analysis/stats/words
Get word statistics for the current user.

**Headers:**
```
Authorization: Bearer YOUR_ACCESS_TOKEN
```

**Query Parameters:**
- `top_n` (int, optional): Number of top words to return (default: 20, max: 100)

**Response (200 OK):**
```json
{
  "total_unique_words": 50,
  "total_word_count": 150,
  "top_words": [
    {
      "id": 1,
      "user_id": 1,
      "word": "fox",
      "frequency": 5
    },
    {
      "id": 2,
      "user_id": 1,
      "word": "quick",
      "frequency": 3
    }
  ]
}
```

#### GET /analysis/words/
Get user's words with optional filtering and pagination.

**Headers:**
```
Authorization: Bearer YOUR_ACCESS_TOKEN
```

**Query Parameters:**
- `search` (string, optional): Search for words containing substring
- `min_frequency` (int, optional): Minimum word frequency (default: 1)
- `page` (int, optional): Page number (default: 1)
- `size` (int, optional): Page size (default: 20, max: 100)

**Response (200 OK):**
```json
{
  "words": [
    {
      "word": "fox",
      "frequency": 5
    },
    {
      "word": "quick",
      "frequency": 3
    }
  ],
  "total": 50,
  "page": 1,
  "size": 20,
  "pages": 3
}
```

## Error Codes

- `200 OK`: Request successful
- `201 Created`: Resource created successfully
- `204 No Content`: Request successful, no content returned
- `400 Bad Request`: Invalid request data
- `401 Unauthorized`: Authentication required or invalid token
- `403 Forbidden`: Access denied
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Server error

## Rate Limiting

Currently, no rate limiting is implemented, but it's recommended for production use.

## Examples

### Complete Workflow Example

1. **Register a user:**
```bash
curl -X POST "http://localhost:8000/auth/register"      -H "Content-Type: application/json"      -d '{"username":"demo","email":"demo@example.com","password":"demo123"}'
```

2. **Login:**
```bash
curl -X POST "http://localhost:8000/auth/login"      -H "Content-Type: application/x-www-form-urlencoded"      -d "username=demo&password=demo123"
```

3. **Create submission:**
```bash
curl -X POST "http://localhost:8000/submissions/"      -H "Authorization: Bearer YOUR_TOKEN"      -H "Content-Type: application/json"      -d '{
       "title": "Fox Story",
       "paragraphs": [
         "The red fox quickly ran through the forest.",
         "Another fox appeared from behind the trees.",
         "Both foxes disappeared into the thick woods."
       ]
     }'
```

4. **Search for word:**
```bash
curl -X GET "http://localhost:8000/analysis/search/fox"      -H "Authorization: Bearer YOUR_TOKEN"
```

This will return the paragraphs where "fox" appears, ordered by frequency and relevance.
