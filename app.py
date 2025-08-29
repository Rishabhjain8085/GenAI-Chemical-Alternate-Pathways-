import streamlit as st
import google.generativeai as genai
import json
from typing import List, Dict
import re

# Configure page
st.set_page_config(
    page_title="Chemistry Reaction Pathways Generator",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for beautiful styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        text-align: center;
        background: linear-gradient(45deg, #FF6B6B, #4ECDC4, #45B7D1);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 2rem;
    }
    
    .subtitle {
        text-align: center;
        color: #666;
        font-size: 1.2rem;
        margin-bottom: 3rem;
    }
    
    .reaction-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        margin: 1rem 0;
        box-shadow: 0 10px 25px rgba(0,0,0,0.1);
    }
    
    .pathway-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 5px solid #4ECDC4;
        margin: 1rem 0;
        box-shadow: 0 5px 15px rgba(0,0,0,0.08);
    }
    
    .step-number {
        background: linear-gradient(45deg, #FF6B6B, #4ECDC4);
        color: white;
        width: 30px;
        height: 30px;
        border-radius: 50%;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-weight: bold;
        margin-right: 10px;
    }
    
    .sample-reaction {
        background: #f8f9ff;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #e1e5f2;
        margin: 0.5rem 0;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .sample-reaction:hover {
        background: #e8edff;
        border-color: #4ECDC4;
        transform: translateY(-2px);
    }
    
    .info-box {
        background: linear-gradient(135deg, #ffeaa7, #fab1a0);
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    
    .stButton > button {
        background: linear-gradient(45deg, #4ECDC4, #44A08D);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 25px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 25px rgba(0,0,0,0.15);
    }
</style>
""", unsafe_allow_html=True)

def configure_gemini_api(api_key: str):
    """Configure Gemini API with the provided key"""
    try:
        genai.configure(api_key=api_key)
        return True
    except Exception as e:
        st.error(f"Error configuring Gemini API: {str(e)}")
        return False

def get_system_prompt():
    """Return the system prompt for chemistry pathway generation"""
    return """You are an expert chemistry AI assistant specialized in generating alternative reaction pathways. 

Your task is to:
1. Analyze the given chemical reaction
2. Generate 3-5 alternative reaction pathways to achieve the same product
3. Explain the mechanisms, conditions, and advantages/disadvantages of each pathway
4. Consider factors like yield, selectivity, cost, safety, and environmental impact

Format your response as a JSON object with the following structure:
{
    "original_reaction": "description of input reaction",
    "target_product": "main product of the reaction",
    "alternative_pathways": [
        {
            "pathway_name": "descriptive name",
            "reaction_equation": "balanced chemical equation",
            "mechanism": "brief mechanism description",
            "conditions": "temperature, pressure, catalysts, solvents",
            "advantages": ["list of advantages"],
            "disadvantages": ["list of disadvantages"],
            "yield_estimate": "typical yield range",
            "difficulty": "Easy/Moderate/Difficult"
        }
    ],
    "recommendations": "which pathway would you recommend and why"
}

Be scientifically accurate and provide practical insights that would be valuable for synthetic chemists."""

def generate_pathways(reaction_input: str, api_key: str):
    """Generate alternative reaction pathways using Gemini API"""
    if not configure_gemini_api(api_key):
        return None
    
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        prompt = f"""
        {get_system_prompt()}
        
        Please analyze this chemical reaction and generate alternative pathways:
        
        Reaction: {reaction_input}
        
        Provide a comprehensive analysis in the JSON format specified above.
        """
        
        response = model.generate_content(prompt)
        
        # Try to extract JSON from the response
        response_text = response.text
        
        # Look for JSON in the response
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group()
            return json.loads(json_str)
        else:
            # If no JSON found, create a structured response from the text
            return {
                "original_reaction": reaction_input,
                "target_product": "Analysis provided",
                "alternative_pathways": [{
                    "pathway_name": "Generated Analysis",
                    "reaction_equation": "See detailed analysis below",
                    "mechanism": response_text[:500] + "...",
                    "conditions": "See full analysis",
                    "advantages": ["Comprehensive analysis provided"],
                    "disadvantages": ["May require further optimization"],
                    "yield_estimate": "Variable",
                    "difficulty": "Moderate"
                }],
                "recommendations": response_text,
                "full_response": response_text
            }
            
    except Exception as e:
        st.error(f"Error generating pathways: {str(e)}")
        return None

def display_pathways(pathways_data: Dict):
    """Display the generated pathways in a beautiful format"""
    
    # Original reaction info
    st.markdown('<div class="reaction-card">', unsafe_allow_html=True)
    st.markdown("### 🧪 **Original Reaction Analysis**")
    st.write(f"**Reaction:** {pathways_data.get('original_reaction', 'N/A')}")
    st.write(f"**Target Product:** {pathways_data.get('target_product', 'N/A')}")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Alternative pathways
    st.markdown("## 🔬 **Alternative Reaction Pathways**")
    
    pathways = pathways_data.get('alternative_pathways', [])
    
    for i, pathway in enumerate(pathways, 1):
        st.markdown('<div class="pathway-card">', unsafe_allow_html=True)
        
        col1, col2 = st.columns([1, 20])
        with col1:
            st.markdown(f'<div class="step-number">{i}</div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f"### **{pathway.get('pathway_name', f'Pathway {i}')}**")
        
        st.markdown(f"**⚗️ Reaction Equation:** `{pathway.get('reaction_equation', 'N/A')}`")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**🔬 Mechanism:**")
            st.write(pathway.get('mechanism', 'N/A'))
            
            st.markdown("**⚙️ Conditions:**")
            st.write(pathway.get('conditions', 'N/A'))
            
            st.markdown(f"**📊 Yield Estimate:** {pathway.get('yield_estimate', 'N/A')}")
            
            difficulty = pathway.get('difficulty', 'Unknown')
            difficulty_color = {"Easy": "green", "Moderate": "orange", "Difficult": "red"}.get(difficulty, "gray")
            st.markdown(f"**⚡ Difficulty:** <span style='color: {difficulty_color}; font-weight: bold;'>{difficulty}</span>", unsafe_allow_html=True)
        
        with col2:
            advantages = pathway.get('advantages', [])
            if advantages:
                st.markdown("**✅ Advantages:**")
                for adv in advantages:
                    st.write(f"• {adv}")
            
            disadvantages = pathway.get('disadvantages', [])
            if disadvantages:
                st.markdown("**❌ Disadvantages:**")
                for dis in disadvantages:
                    st.write(f"• {dis}")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Recommendations
    recommendations = pathways_data.get('recommendations', '')
    if recommendations:
        st.markdown('<div class="info-box">', unsafe_allow_html=True)
        st.markdown("## 💡 **Expert Recommendations**")
        st.write(recommendations)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Full response if available (for fallback cases)
    full_response = pathways_data.get('full_response', '')
    if full_response and full_response != recommendations:
        with st.expander("📋 **View Full Analysis**"):
            st.write(full_response)

def main():
    # Header
    st.markdown('<h1 class="main-header">🧪 Chemistry Reaction Pathways Generator</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Discover alternative synthetic routes with AI-powered analysis</p>', unsafe_allow_html=True)
    
    # Sidebar for API configuration
    with st.sidebar:
        st.markdown("### ⚙️ **Configuration**")
        api_key = st.text_input("Enter your Gemini API Key", type="password", help="Get your API key from Google AI Studio")
        
        if api_key:
            st.success("✅ API Key configured!")
        else:
            st.warning("⚠️ Please enter your Gemini API key to continue")
        
        st.markdown("### 📚 **About**")
        st.info("This tool uses Google's Gemini AI to generate alternative synthetic pathways for chemical reactions. Perfect for synthetic chemists looking to explore different approaches to their target molecules.")
        
        st.markdown("### 🔗 **Get API Key**")
        st.markdown("[Get Gemini API Key](https://makersuite.google.com/app/apikey)")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 📝 **Enter Your Reaction**")
        
        # Input methods
        input_method = st.radio("Choose input method:", ["✏️ Manual Input", "📋 Sample Reactions"], horizontal=True)
        
        if input_method == "✏️ Manual Input":
            reaction_input = st.text_area(
                "Enter your chemical reaction:",
                placeholder="e.g., C6H5CH2Br + NaCN → C6H5CH2CN + NaBr (Nucleophilic substitution)",
                height=100
            )
        else:
            st.markdown("**Select a sample reaction:**")
            
            sample_reactions = [
                "C6H5CH2Br + NaCN → C6H5CH2CN + NaBr (Benzyl cyanide synthesis)",
                "CH3CH2OH → CH3CHO + H2 (Ethanol to acetaldehyde oxidation)",
                "C6H6 + CH3Cl → C6H5CH3 + HCl (Friedel-Crafts methylation)",
                "CH3COOH + C2H5OH → CH3COOC2H5 + H2O (Esterification)",
                "C6H5NO2 → C6H5NH2 (Nitrobenzene reduction to aniline)"
            ]
            
            selected_reaction = st.selectbox("Choose a reaction:", [""] + sample_reactions)
            reaction_input = selected_reaction
            
            if selected_reaction:
                st.markdown('<div class="sample-reaction">', unsafe_allow_html=True)
                st.write(f"**Selected:** {selected_reaction}")
                st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown("### 🎯 **Quick Tips**")
        st.markdown("""
        **For best results:**
        • Include reactants and products
        • Mention reaction type if known
        • Specify conditions if relevant
        • Use standard chemical notation
        
        **Example formats:**
        • A + B → C + D
        • Benzene + Cl2 → Chlorobenzene
        • Grignard reaction of...
        """)
    
    # Generate button
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        generate_button = st.button("🚀 **Generate Alternative Pathways**", use_container_width=True)
    
    # Generate and display results
    if generate_button:
        if not api_key:
            st.error("❌ Please enter your Gemini API key in the sidebar first!")
        elif not reaction_input:
            st.error("❌ Please enter a chemical reaction!")
        else:
            with st.spinner("🧠 Analyzing reaction and generating alternative pathways..."):
                pathways_data = generate_pathways(reaction_input, api_key)
                
                if pathways_data:
                    st.success("✅ Alternative pathways generated successfully!")
                    display_pathways(pathways_data)
                else:
                    st.error("❌ Failed to generate pathways. Please check your API key and try again.")

if __name__ == "__main__":
    main()