# reasoning_engine.py

import json
from anthropic import Anthropic


from openai import OpenAI
import os

key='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'
client = OpenAI(
    api_key=key,
    base_url="https://api.groq.com/openai/v1",
)




class IngredientAnalyzer:
    def __init__(self):
        
        with open('knowledge_base.json') as f:
            self.knowledge = json.load(f)
    
    def extract_ingredients(self, text):
        """Parse ingredient list from text"""
        # Simple approach: split by comma
        ingredients = [i.strip() for i in text.split(',')]
        return ingredients
    
    def lookup_knowledge(self, ingredient_name):
        """Find ingredient in knowledge base"""
        # Fuzzy matching
        ingredient_lower = ingredient_name.lower()
        
        for key, data in self.knowledge['ingredients'].items():
            if key in ingredient_lower or ingredient_lower in key:
                return data
        
        return None
    
    def detect_contradictions(self, ingredients, product_text):
        """Find marketing claim vs ingredient contradictions"""
        contradictions = []
        
        # Check "sugar-free" but has high-GI ingredients
        if "sugar free" in product_text.lower() or "sugar-free" in product_text.lower():
            high_gi = ['maltodextrin', 'dextrose', 'corn syrup']
            for ing in ingredients:
                if any(x in ing.lower() for x in high_gi):
                    contradictions.append({
                        'claim': 'sugar-free',
                        'reality': f'Contains {ing} which spikes blood sugar',
                        'severity': 'high'
                    })
        
        # Check "natural" but has artificial colors
        if "natural" in product_text.lower() or "all natural" in product_text.lower():
            artificial = ['red 40', 'yellow 5', 'blue 1', 'artificial']
            for ing in ingredients:
                if any(x in ing.lower() for x in artificial):
                    contradictions.append({
                        'claim': 'natural',
                        'reality': f'Contains {ing} (synthetic)',
                        'severity': 'medium'
                    })
        
        return contradictions
    
    def analyze(self, ingredients_text, user_context=""):
        """Main analysis function"""
        
        # Extract ingredients
        ingredients = self.extract_ingredients(ingredients_text)
        
        # Look up knowledge for each
        ingredient_data = {}
        for ing in ingredients:
            data = self.lookup_knowledge(ing)
            if data:
                ingredient_data[ing] = data
        
        # Detect contradictions
        contradictions = self.detect_contradictions(ingredients, ingredients_text)
        
        # Build prompt for AI
        prompt = self._build_prompt(
            ingredients, 
            ingredient_data, 
            contradictions,
            user_context
        )
        
        response = client.responses.create(
        input="Explain the importance of fast language models",
        model="openai/gpt-oss-20b")
    
        return response.output_text
        
    
    
    def _build_prompt(self, ingredients, data, contradictions, context):
        prompt = f"""Analyze these ingredients and help the user understand what matters:

INGREDIENTS LIST:
{', '.join(ingredients)}

KNOWLEDGE BASE DATA:
{json.dumps(data, indent=2)}

DETECTED CONTRADICTIONS:
{json.dumps(contradictions, indent=2) if contradictions else "None"}

USER CONTEXT:
{context if context else "Not specified - infer likely concerns"}

Provide a reasoning-driven analysis following your system instructions."""
        
        return prompt