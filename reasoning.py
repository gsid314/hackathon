# reasoning_engine.py

import json
from openai import OpenAI
import os

key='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' 
client = OpenAI( api_key=key, base_url="https://api.groq.com/openai/v1" )

class IngredientAnalyzer:
    def __init__(self, knowledge_path="ingredients.json"):
        with open(knowledge_path, "r", encoding="utf-8") as f:
            self.knowledge = json.load(f)

    def extract_ingredients(self, text):
        """Parse ingredient list from text"""
        return [i.strip() for i in text.split(",") if i.strip()]

    def lookup_knowledge(self, ingredient_name):
        """Find ingredient in knowledge base"""
        ingredient_lower = ingredient_name.lower()

        for key, data in self.knowledge["ingredients"].items():
            if key in ingredient_lower or ingredient_lower in key:
                return data

        return None

    def detect_contradictions(self, ingredients, product_text):
        """Find marketing claim vs ingredient contradictions"""
        contradictions = []

        text = product_text.lower()

        if "sugar free" in text or "sugar-free" in text:
            high_gi = ["maltodextrin", "dextrose", "corn syrup"]
            for ing in ingredients:
                if any(x in ing.lower() for x in high_gi):
                    contradictions.append({
                        "claim": "sugar-free",
                        "reality": f"Contains {ing} which spikes blood sugar",
                        "severity": "high"
                    })

        if "natural" in text or "all natural" in text:
            artificial = ["red 40", "yellow 5", "blue 1", "artificial"]
            for ing in ingredients:
                if any(x in ing.lower() for x in artificial):
                    contradictions.append({
                        "claim": "natural",
                        "reality": f"Contains {ing} (synthetic)",
                        "severity": "medium"
                    })

        return contradictions

    def analyze(self, ingredients_text, user_context=""):
        ingredients = self.extract_ingredients(ingredients_text)

        ingredient_data = {}
        for ing in ingredients:
            data = self.lookup_knowledge(ing)
            if data:
                ingredient_data[ing] = data

        contradictions = self.detect_contradictions(ingredients, ingredients_text)

        prompt = self._build_prompt(
            ingredients,
            ingredient_data,
            contradictions,
            user_context
        )

        response = client.responses.create(
            model="openai/gpt-oss-20b",
            input=prompt
        )

        return response.output_text

    def _build_prompt(self, ingredients, data, contradictions, context):
        return f"""
Analyze these ingredients and help the user understand what matters.

INGREDIENTS:
{', '.join(ingredients)}

KNOWLEDGE:
{json.dumps(data, indent=2)}

CONTRADICTIONS:
{json.dumps(contradictions, indent=2) if contradictions else "None"}

USER CONTEXT:
{context if context else "Not specified"}
"""
