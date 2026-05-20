"""
Production-grade product parser using OpenAI Function Calling.
"""

import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from test_inputs import TEST_INPUTS

# -----------------------------
# Load environment variables
# -----------------------------
load_dotenv(override=True)

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

MODEL = "gpt-5.4-mini"

# -----------------------------
# Tool schema
# -----------------------------
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "extract_product",
            "description": "Extract structured product information from text.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Product name"
                    },
                    "price": {
                        "type": ["number", "null"],
                        "description": "Product price"
                    },
                    "category": {
                        "type": "string",
                        "description": "Product category"
                    }
                },
                "required": ["name", "price", "category"],
                "additionalProperties": False
            }
        }
    }
]

def validate_product(product: dict) -> dict:
    """
    Validate extracted product fields.

    Args:
        product (dict): Parsed product data.

    Returns:
        dict: Validated product dictionary.

    Raises:
        ValueError: If validation fails.
    """

    # Validate name
    if not isinstance(product["name"], str) or not product["name"].strip():
        raise ValueError("Invalid product name.")

    # Validate price
    if product["price"] is not None:

        if not isinstance(product["price"], (int, float)):
            raise ValueError("Price must be numeric or null.")

        if product["price"] <= 0:
            raise ValueError("Price must be positive.")

    # Validate category
    if (
    not isinstance(product["category"], str)
    or not product["category"].strip()
    ):
        raise ValueError("Invalid category.")


    product["name"] = product["name"].strip()
    product["category"] = product["category"].strip().title()
    return product


def parse_product(text: str, retries: int = 3) -> dict:
    """
    Parse product information from raw text using OpenAI.

    Args:
        text (str): Unstructured product description.
        retries (int): Number of retry attempts.

    Returns:
        dict: Structured product information.
    """

    for attempt in range(retries):

        try:
            response = client.chat.completions.create(
                model=MODEL,

                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Extract product information accurately. "
                            "Return null if price is missing."
                        )
                    },
                    {
                        "role": "user",
                        "content": text
                    }
                ],

                tools=TOOLS,

                tool_choice={
                    "type": "function",
                    "function": {
                        "name": "extract_product"
                    }
                },

                temperature=0
            )

            # Extract tool call arguments
            tool_call = response.choices[0].message.tool_calls[0]

            arguments = tool_call.function.arguments

            # Convert JSON string to Python dictionary
            product = json.loads(arguments)

            # Validate output
            validated_product = validate_product(product)

            return validated_product

        except Exception as error:

            wait_time = 2 ** attempt

            print(f"Attempt {attempt + 1} failed: {error}")

            if attempt < retries - 1:

                print(f"Retrying in {wait_time} seconds...")

                time.sleep(wait_time)

            else:
                raise RuntimeError(
                    f"Failed after {retries} attempts."
                ) from error


def parse_product_json_mode(text: str) -> dict:
    """
    Parse product information using JSON mode.

    Args:
        text (str): Raw product description.

    Returns:
        dict: Structured product information.
    """

    try:

        response = client.chat.completions.create(
            model=MODEL,

            response_format={
                "type": "json_object"
            },

            messages=[
                {
                    "role": "system",
                    "content": (
                        "Extract product information from the text "
                        "and return JSON with keys: "
                        "name, price, category. "
                        "Return null if price is missing."
                    )
                },
                {
                    "role": "user",
                    "content": text
                }
            ],

            temperature=0
        )

        # Extract content
        content = response.choices[0].message.content

        # Convert JSON string to dictionary
        product = json.loads(content)

        # Validate output
        validated_product = validate_product(product)

        return validated_product

    except Exception as error:

        raise RuntimeError(
            f"JSON mode parsing failed: {error}"
        ) from error


def save_results(results: list, output_path: str) -> None:
    """
    Save parsed results to a JSON file.

    Args:
        results (list): Parsed product results.
        output_path (str): File path to save output.
    """

    path = Path(output_path)

    # Create folder if it doesn't exist
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as file:

        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )


def main():
    """
    Run parser on all test inputs.
    """

    results = []

    for index, text in enumerate(TEST_INPUTS, start=1):

        print(f"\nTest Case {index}")
        print("-" * 50)

        print(text)

        try:

            parsed = parse_product(text)

            print("\nParsed Output:")

            print(json.dumps(parsed, indent=4))

            json_mode_output = parse_product_json_mode(text)

            print("\nJSON Mode Output:")

            print(json.dumps(json_mode_output, indent=4))

            results.append(parsed)

        except Exception as error:

            print(f"Error: {error}")

    # Save outputs
    save_results(
        results,
        "sample_outputs/results.json"
    )

    print("\nResults saved successfully.")


if __name__ == "__main__":
    main()