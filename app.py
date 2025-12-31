# app.py - Basic structure

import streamlit as st
from anthropic import Anthropic
import json
import reasoning

analyzer = reasoning.IngredientAnalyzer()

st.set_page_config(page_title="IngredientIQ", page_icon="🔬")

# Sidebar
st.sidebar.title("IngredientIQ")
st.sidebar.write("Your AI Food Companion")

# Main interface
st.title("🔬 IngredientIQ")
st.write("Stop reading labels. Start understanding food.")

# Input methods
input_method = st.radio(
    "How would you like to share ingredients?",
    ["📝 Paste text", "📸 Upload image", "💬 Type a question"]
)

if input_method == "📝 Paste text":
    ingredients_text = st.text_area(
        "Paste ingredient list:",
        placeholder="Water, Sugar, Sodium Benzoate, Red 40..."
    )
    
if input_method == "📸 Upload image":
    uploaded_file = st.file_uploader("Upload ingredient photo", type=['png', 'jpg', 'jpeg'])
    if uploaded_file:
        st.image(uploaded_file)
        # OCR processing here
        
if input_method == "💬 Type a question":
    question = st.text_input("Ask about an ingredient:", placeholder="What is maltodextrin?")

# Process button
if st.button("Analyze", type="primary"):
    with st.spinner("Analyzing ingredients..."):
        # Call AI here
        response = analyzer.analyze_ingredients(ingredients_text)
        st.markdown(response)