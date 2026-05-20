# Product Parser

A production-grade Python script that extracts structured product information from raw, unstructured text using the OpenAI API.

This project simulates real-world NLP data extraction pipelines used in:
- e-commerce systems
- product cataloguing
- AI ingestion workflows
- marketplace automation

---

# Objective

Given messy product descriptions, the script extracts and returns structured JSON in the following format:

```json
{
  "name": "string",
  "price": float,
  "category": "string"
}
```

---

# Features

- OpenAI Function Calling
- Strict schema enforcement
- Structured JSON extraction
- Validation layer
- Retry mechanism with exponential backoff
- JSON Mode implementation using `response_format`
- Environment variable security using `.env`
- Multiple realistic test cases
- JSON output saving

---

# Project Structure

```text
product-parser/
├── product_parser.py
├── requirements.txt
├── .env.example
├── test_inputs.py
├── sample_outputs/
│   └── results.json
└── README.md
```

---

# Technologies Used

- Python
- OpenAI API
- python-dotenv

---

# Setup Instructions

## 1. Clone the Repository

```bash
git clone <your_repo_url>
```

## 2. Navigate into the Project Folder

```bash
cd product-parser
```

## 3. Create Virtual Environment

```bash
python -m venv venv
```

## 4. Activate Virtual Environment

### Windows PowerShell

```powershell
venv\Scripts\activate
```

### macOS/Linux

```bash
source venv/bin/activate
```

---

# Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Configure API Key

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_api_key_here
```

---

# Run the Script

```bash
python product_parser.py
```

---

# Example Input

```text
Nike Air Max 90 – great for running, just ₹4,500 only!
```

# Example Output

```json
{
  "name": "Nike Air Max 90",
  "price": 4500,
  "category": "Running Shoes"
}
```

---

# Validation Rules

The parser validates that:

- `name` is a non-empty string
- `price` is a positive number or null
- `category` is a non-empty string

Descriptive errors are raised for malformed responses.

---

# Function Calling Approach

The primary implementation uses OpenAI Function Calling.

A strict tool schema is defined with:
- required fields
- fixed data types
- additional property restrictions

This ensures highly reliable structured outputs.

---


# Bonus: JSON Mode Approach

An alternative implementation was also added using:

```python
response_format={"type": "json_object"}
```

This approach directly requests structured JSON responses without using tool/function calling.

However, Function Calling was found to be more reliable because:
- schema enforcement is stronger
- field consistency is better
- hallucinated fields are reduced
- parsing is safer and easier

# Reliability Comparison

Two approaches were implemented in this project:

1. OpenAI Function Calling
2. JSON Mode using `response_format={"type": "json_object"}`

During testing, Function Calling proved to be more reliable because it strictly enforced field types and schema structure. Numeric values such as `price` were consistently returned as proper numbers.

In contrast, JSON Mode occasionally returned numeric fields as strings (for example `"4500"` instead of `4500`), which caused validation failures. Although JSON Mode guarantees valid JSON syntax, it does not enforce strict typing as strongly as Function Calling.

Overall, Function Calling is better suited for production-grade structured extraction pipelines because it provides stronger schema enforcement, more predictable outputs, and reduced parsing errors.

---



# Design Decisions

- `temperature=0` used for deterministic extraction
- Retry mechanism implemented for API reliability
- Validation layer added for production-style robustness
- Both Function Calling and JSON Mode approaches were implemented for comparison
- Outputs saved as JSON for downstream processing

---

# Sample Test Cases

The parser was tested against:
- multiple currencies
- missing prices
- ambiguous categories
- messy formatting
- natural language descriptions

---

# Output File

Parsed outputs are automatically saved to:

```text
sample_outputs/results.json
```

---

# Notes

- `.env` is excluded from GitHub using `.gitignore`
- API keys are never hardcoded
- Code follows PEP 8 style conventions