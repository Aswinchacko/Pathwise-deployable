import os
import json
import logging
import asyncio
from typing import Optional, Dict, Any
from groq import AsyncGroq
from app.core.config import get_settings
from app.models.content import MicroTopic, ContentType

settings = get_settings()

class AIGeneratorService:
    def __init__(self):
        self.api_key = settings.GROQ_API_KEY
        self.client = AsyncGroq(api_key=self.api_key)
        self.model = "llama-3.3-70b-versatile" # Powerful, versatile model
        self.backup_model = "llama-3.1-8b-instant" # Fast backup model

    async def generate_micro_topic(self, title: str, context: str, difficulty: str = "Beginner") -> MicroTopic:
        """
        Generates structured micro-learning content for a specific topic using Groq AI.
        """
        prompt = f"""
        You are an expert technical educator and social media influencer.
        Your task is to create an engaging, multi-slide social media "carousel" post (like Instagram/Linkedin) about: "{title}"
        Context: {context}
        Target Audience Difficulty: {difficulty}

        You MUST generate content that is broken down into digestible "slides" or "cards". 
        Aim for 5-7 slides. Use emojis, punchy text, and clear examples.
        
        Output MUST be valid JSON with this exact structure:
        {{
            "title": "{title}",
            "short_explanation": "A brief 2-sentence summary of the topic.",
            "slides": [
                {{ "title": "Hook/Intro", "content": "Engaging hook with emoji and core concept definition." }},
                {{ "title": "How it works", "content": "Explanation using simple language." }},
                {{ "title": "Code/Example", "content": "Brief code snippet or visual analogy." }},
                {{ "title": "Why specific?", "content": "Why is this important?" }},
                {{ "title": "Pro Tip", "content": "Best practice or secret tip." }}
            ],
            "key_points": [
                "Key takeaway 1",
                "Key takeaway 2", 
                "Key takeaway 3"
            ],
            "example": "A standalone, copy-pasteable code snippet or cheat-sheet summary.",
            "challenge": "A practical mini-project or exercise for the reader.",
            "estimated_duration_minutes": 5
        }}

        Do not include markdown formatting like ```json. Just return the raw JSON string.
        IMPORTANT: Ensure all newlines in string values are escaped (i.e., use \\n, not actual line breaks).
        """
        
        # Check if API key is valid / not placeholder
        if not self.api_key or "your-groq-api-key" in self.api_key:
             logging.warning("No valid Groq API Key found. Using mock content.")
             return self._generate_mock_content(title)

        # Try primary model first, then backup
        models_to_try = [self.model, self.backup_model]
        
        for current_model in models_to_try:
            try:
                chat_completion = await self.client.chat.completions.create(
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a helpful JSON-only API assistant."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    model=current_model,
                    temperature=0.3, 
                    max_tokens=2000, 
                )

                response_content = chat_completion.choices[0].message.content
                # Clean possible markdown artifacts
                cleaned_content = response_content.replace("```json", "").replace("```", "").strip()
                
                data = json.loads(cleaned_content, strict=False)
                
                # Validation check
                if "slides" not in data or not data["slides"]:
                    # Fallback if AI ignores slides instructions (rare but possible)
                    if "short_explanation" in data:
                        data["slides"] = [{"title": "Overview", "content": data["short_explanation"]}]
                    else:
                        raise ValueError("Generated content missing slides")

                # Map to Pydantic Model
                return MicroTopic(
                    topic_id=f"topic_{abs(hash(title))}", 
                    title=data.get("title", title),
                    short_explanation=data.get("short_explanation", ""),
                    slides=data.get("slides", []),
                    key_points=data.get("key_points", []),
                    example=data.get("example", ""),
                    challenge=data.get("challenge", ""),
                    estimated_duration_minutes=data.get("estimated_duration_minutes", 5),
                    content_type=ContentType.TEXT
                )

            except json.JSONDecodeError as e:
                logging.error(f"Model {current_model} returned invalid JSON: {e}")
                # If backup also fails, loop will exit
            except Exception as e:
                logging.error(f"Model {current_model} API Error: {e}")
        
        # If all models fail
        return self._generate_mock_content(title)

    def _generate_mock_content(self, title: str) -> MicroTopic:
        """
        Generate high-quality simulated content when AI is unavailable.
        Uses a lookup table for common topics to ensure accuracy.
        """
        title_lower = title.lower()
        
        # Pre-defined content library for common Python topics
        # This acts as a high-quality fallback "Offline Mode"
        content_library = {
            "generators": {
                "title": "Generators and Iterators",
                "explanation": "Generators are a simple way to create iterators using functions. Unlike regular functions which return a single value, generators use the `yield` keyword to return a sequence of values one by one, pausing execution between each yield. This makes them memory efficient as they generate items on the fly rather than storing them in memory.",
                "points": [
                    "Use `yield` instead of `return` to create a generator.",
                    "Generators are memory efficient for large datasets.",
                    "The `next()` function retrieves the next item from a generator."
                ],
                "example": "def count_up_to(n):\n    count = 1\n    while count <= n:\n        yield count\n        count += 1\n\nfor number in count_up_to(5):\n    print(number)",
                "challenge": "Write a generator function that yields the Fibonacci sequence up to a given number n."
            },
            "decorators": {
                "title": "Python Decorators",
                "explanation": "Decorators are a powerful way to modify or enhance the behavior of functions or methods without changing their source code. They are functions that take another function as an argument and return a new function. Decorators are commonly used for logging, access control, and instrumentation.",
                "points": [
                    "Decorators wrap a function, modifying its behavior.",
                    "Defined using the `@decorator_name` syntax above a function.",
                    "Can be stacked (multiple decorators on one function)."
                ],
                "example": "def my_decorator(func):\n    def wrapper():\n        print('Something is happening before the function is called.')\n        func()\n        print('Something is happening after the function is called.')\n    return wrapper\n\n@my_decorator\ndef say_hello():\n    print('Hello!')",
                "challenge": "Create a timer decorator that measures and prints the execution time of any function it decorates."
            },
            "context managers": {
                "title": "Context Managers",
                "explanation": "Context managers allow you to allocate and release resources precisely when you want to. The most widely used example of context managers is the `with` statement. They ensure that resources like file handles or network connections are properly closed even if exceptions occur.",
                "points": [
                    "Managed using the `with` statement.",
                    "Automatically handles setup and teardown of resources.",
                    "Commonly used for file operations (`open()`)."
                ],
                "example": "with open('example.txt', 'w') as file:\n    file.write('Hello, World!')\n# File is automatically closed here",
                "challenge": "Write a custom context manager class that prints 'Entering' when entering the block and 'Exiting' when leaving it."
            },
            "list comprehensions": {
                "title": "List Comprehensions",
                "explanation": "List comprehensions provide a concise way to create lists. Common applications are to make new lists where each element is the result of some operations applied to each member of another sequence or iterable, or to create a subsequence of those elements that satisfy a certain condition.",
                "points": [
                    "More concise than standard for loops.",
                    "Basic syntax: `[expression for item in iterable if condition]`.",
                    "Can perform filtering and transformation in a single line."
                ],
                "example": "squares = [x**2 for x in range(10)]\n# Output: [0, 1, 4, 9, 16, 25, 36, 49, 64, 81]\n\nevens = [x for x in range(10) if x % 2 == 0]\n# Output: [0, 2, 4, 6, 8]",
                "challenge": "Use a list comprehension to create a list of all words in a sentence that have more than 3 letters."
            },
            "dictionaries": {
                "title": "Dictionaries",
                "explanation": "A dictionary is a collection which is ordered (as of Python 3.7+), changeable, and does not allow duplicates. Dictionaries are used to store data values in key:value pairs. They are optimized for retrieving data. Keys must be immutable types (strings, numbers, tuples).",
                "points": [
                    "Stores data in key-value pairs.",
                    "Keys must be unique and immutable.",
                    "Access values using keys: `my_dict['key']`."
                ],
                "example": "student = {\n    'name': 'John',\n    'age': 25,\n    'courses': ['Math', 'CompSci']\n}\nprint(student['name'])",
                "challenge": "Create a dictionary counting the frequency of each char in the string 'hello world'."
            },
             "sets": {
                "title": "Sets",
                "explanation": "A set is an unordered collection of unique elements. Sets are used to store multiple items in a single variable. They are useful for removing duplicates from a list or performing mathematical set operations like union, intersection, difference, and symmetric difference.",
                "points": [
                    "Unordered and unindexed.",
                    "No duplicate members allowed.",
                    "Supports mathematical set operations."
                ],
                "example": "fruits = {'apple', 'banana', 'cherry'}\nfruits.add('orange')\nprint(fruits)",
                "challenge": "Given two lists, use sets to find elements that are common to both lists."
            }
        }

        # Check for matches in library
        for key, content in content_library.items():
            if key in title_lower:
                return MicroTopic(
                    topic_id=f"sim_{abs(hash(title))}",
                    title=content["title"],
                    short_explanation=content["explanation"],
                    key_points=content["points"],
                    example=content["example"],
                    challenge=content["challenge"],
                    estimated_duration_minutes=5,
                    content_type=ContentType.TEXT
                )

        # Fallback for unknown topics (Generic but clean)
        return MicroTopic(
            topic_id=f"error_{abs(hash(title))}",
            title="Error Generating Content",
            short_explanation=f"We encountered an error while generating content for '{title}'. Please try again later.",
            key_points=[],
            example="",
            challenge="",
            estimated_duration_minutes=0,
            content_type=ContentType.TEXT
        )

ai_service = AIGeneratorService()
