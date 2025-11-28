import os
from typing import Dict, List, Any
from langchain.agents import Tool, AgentExecutor, create_react_agent
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain.tools import tool
import requests
import json
from datetime import datetime

# Configuration - Add your API keys here
OPENAI_API_KEY = "your-openai-api-key-here"
RENTBERRY_API_KEY = "your-rentberry-api-key-here"  # For real estate data
CRIMEOMETER_API_KEY = "your-crimeometer-api-key-here"  # For crime data
GREATSCHOOLS_API_KEY = "your-greatschools-api-key-here"  # For school data

# Set OpenAI API key
os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY

# Initialize LLM
llm = ChatOpenAI(temperature=0, model="gpt-4")

# Tool 1: Get Property Pricing Data
@tool
def get_property_pricing(address: str) -> str:
    """Get property pricing information and market comparables for a given address."""
    try:
        # Simulated API call - replace with actual API endpoint
        # In production, you would use a real estate API like Rentberry, Zillow, or Realty Mole
        
        # Mock response for demonstration
        mock_data = {
            "address": address,
            "estimated_value": "$450,000",
            "price_per_sqft": "$225",
            "comparables": [
                {"address": "123 Nearby St", "price": "$445,000", "sqft": "1,980"},
                {"address": "456 Similar Ave", "price": "$465,000", "sqft": "2,100"}
            ],
            "market_trend": "Up 3.5% YoY",
            "days_on_market_avg": "28 days"
        }
        
        return f"""
        Property Pricing Analysis for {address}:
        - Estimated Value: {mock_data['estimated_value']}
        - Price per Sq Ft: {mock_data['price_per_sqft']}
        - Market Trend: {mock_data['market_trend']}
        - Average Days on Market: {mock_data['days_on_market_avg']}
        
        Comparable Properties:
        {json.dumps(mock_data['comparables'], indent=2)}
        """
        
    except Exception as e:
        return f"Error fetching property pricing data: {str(e)}"

# Tool 2: Get Crime Data
@tool
def get_crime_data(address: str) -> str:
    """Get crime statistics and safety ratings for the property area."""
    try:
        # Simulated API call - replace with actual Crimeometer API
        # API endpoint: https://api.crimeometer.com/v1/incidents/raw-data
        
        # Mock response
        mock_crime_data = {
            "address": address,
            "crime_rating": "B+",
            "safety_score": 78,
            "incidents_last_year": 45,
            "most_common_crimes": ["Theft", "Vandalism", "Traffic Violations"],
            "violent_crime_rate": "Low",
            "property_crime_rate": "Moderate"
        }
        
        return f"""
        Crime & Safety Analysis for {address}:
        - Safety Rating: {mock_crime_data['crime_rating']}
        - Safety Score: {mock_crime_data['safety_score']}/100
        - Incidents Last Year: {mock_crime_data['incidents_last_year']}
        - Violent Crime Rate: {mock_crime_data['violent_crime_rate']}
        - Property Crime Rate: {mock_crime_data['property_crime_rate']}
        - Most Common Crimes: {', '.join(mock_crime_data['most_common_crimes'])}
        """
        
    except Exception as e:
        return f"Error fetching crime data: {str(e)}"

# Tool 3: Get School Rankings
@tool
def get_school_rankings(address: str) -> str:
    """Get information about nearby schools and their rankings."""
    try:
        # Simulated API call - replace with actual GreatSchools API
        # API endpoint: https://api.greatschools.org/schools/nearby
        
        # Mock response
        mock_school_data = {
            "elementary_schools": [
                {"name": "Lincoln Elementary", "rating": 8, "distance": "0.5 miles"},
                {"name": "Washington Elementary", "rating": 7, "distance": "0.8 miles"}
            ],
            "middle_schools": [
                {"name": "Jefferson Middle", "rating": 7, "distance": "1.2 miles"}
            ],
            "high_schools": [
                {"name": "Roosevelt High", "rating": 9, "distance": "1.5 miles"}
            ]
        }
        
        school_info = f"School Rankings for {address}:\n\n"
        
        for school_type, schools in mock_school_data.items():
            school_info += f"{school_type.replace('_', ' ').title()}:\n"
            for school in schools:
                school_info += f"  - {school['name']}: Rating {school['rating']}/10, Distance: {school['distance']}\n"
            school_info += "\n"
        
        return school_info
        
    except Exception as e:
        return f"Error fetching school data: {str(e)}"

# Tool 4: Generate Comprehensive Report
@tool
def generate_property_report(address: str) -> str:
    """Generate a comprehensive property analysis report combining all data sources."""
    try:
        pricing_data = get_property_pricing.invoke({"address": address})
        crime_data = get_crime_data.invoke({"address": address})
        school_data = get_school_rankings.invoke({"address": address})
        
        report = f"""
        ====================================
        COMPREHENSIVE PROPERTY ANALYSIS REPORT
        ====================================
        
        Property Address: {address}
        Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        {pricing_data}
        
        {crime_data}
        
        {school_data}
        
        INVESTMENT RECOMMENDATION:
        Based on the analysis above, this property shows:
        - Strong market value with competitive pricing
        - Good safety ratings for the neighborhood
        - Access to quality educational institutions
        
        Consider this property if these factors align with your investment goals.
        ====================================
        """
        
        return report
        
    except Exception as e:
        return f"Error generating report: {str(e)}"

# Create tools list
tools = [
    get_property_pricing,
    get_crime_data,
    get_school_rankings,
    generate_property_report
]

# Create the prompt template
prompt = PromptTemplate(
    input_variables=["input", "agent_scratchpad", "tools", "tool_names"],
    template="""You are a Real Estate Property Analyzer Agent. Your job is to help users analyze properties by providing comprehensive information about pricing, crime statistics, and school rankings.

Available tools:
{tools}

Tool names: {tool_names}

When analyzing a property, you should:
1. Get property pricing and market comparables
2. Check crime statistics and safety ratings
3. Look up nearby school rankings
4. Generate a comprehensive report if requested

Use the tools to gather information and provide detailed, helpful analysis.

Current task: {input}

{agent_scratchpad}"""
)

# Create the agent
agent = create_react_agent(
    llm=llm,
    tools=tools,
    prompt=prompt
)

# Create agent executor
agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True,
    max_iterations=5
)

# Main function to run the analyzer
def analyze_property(address: str, analysis_type: str = "comprehensive"):
    """
    Analyze a property based on the specified analysis type.
    
    Args:
        address: The property address to analyze
        analysis_type: Type of analysis ('pricing', 'crime', 'schools', or 'comprehensive')
    """
    
    if analysis_type == "comprehensive":
        query = f"Generate a comprehensive property report for {address}"
    elif analysis_type == "pricing":
        query = f"Get property pricing information for {address}"
    elif analysis_type == "crime":
        query = f"Get crime statistics for {address}"
    elif analysis_type == "schools":
        query = f"Get school rankings near {address}"
    else:
        query = f"Analyze the property at {address}"
    
    try:
        result = agent_executor.invoke({"input": query})
        return result["output"]
    except Exception as e:
        return f"Error during analysis: {str(e)}"

# Example usage
if __name__ == "__main__":
    # Example property addresses
    test_addresses = [
        "123 Main Street, San Francisco, CA 94105",
        "456 Oak Avenue, Austin, TX 78701"
    ]
    
    print("Real Estate Property Analyzer Agent")
    print("=" * 50)
    
    # Analyze first property
    for address in test_addresses[:1]:  # Analyzing just one for demo
        print(f"\nAnalyzing property: {address}")
        print("-" * 50)
        
        # Get comprehensive analysis
        result = analyze_property(address, "comprehensive")
        print(result)
        
        # You can also get specific analyses:
        # pricing_only = analyze_property(address, "pricing")
        # crime_only = analyze_property(address, "crime")
        # schools_only = analyze_property(address, "schools")