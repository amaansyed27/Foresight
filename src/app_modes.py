"""
Application Modes module for Foresight Corporate Strategy Co-pilot
Handles the three main modes: Market Intelligence, Crisis Simulation, and Legal Inquiry
"""

import asyncio
import logging
from typing import Dict, Any, Optional, List
from enum import Enum
from src.ai_service import get_ai_service
from src.financial_service import get_financial_service
from src.document_service import get_document_service

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AppMode(Enum):
    """Enumeration of application modes"""
    MARKET_INTELLIGENCE = "market_intelligence"
    CRISIS_SIMULATION = "crisis_simulation"
    LEGAL_INQUIRY = "legal_inquiry"

class ForesightApp:
    """Main application class that orchestrates different modes"""
    
    def __init__(self):
        """Initialize the Foresight application"""
        self.ai_service = get_ai_service()
        self.financial_service = get_financial_service()
        self.document_service = get_document_service()
        self.current_mode = AppMode.MARKET_INTELLIGENCE
        
        # Legal disclaimer
        self.legal_disclaimer = """
⚠️ **LEGAL DISCLAIMER**: The legal information provided is preliminary and for informational purposes only. 
This does not constitute legal advice. Please consult with qualified legal professionals for specific legal matters.
"""
        
        # Financial disclaimer
        self.financial_disclaimer = """
⚠️ **FINANCIAL DISCLAIMER**: Financial data and market intelligence are for informational purposes only 
and should not be considered as investment advice.
"""
    
    async def initialize(self) -> Dict[str, Any]:
        """Initialize the application and its services"""
        try:
            logger.info("Initializing Foresight application...")
            
            # Initialize legal knowledge base
            legal_init_result = await self.document_service.initialize_legal_knowledge_base(self.ai_service)
            
            # Get service statuses
            ai_status = self.ai_service.get_service_status()
            financial_status = self.financial_service.get_service_status()
            db_stats = self.document_service.get_database_stats()
            
            return {
                "status": "initialized",
                "services": {
                    "ai_service": ai_status,
                    "financial_service": financial_status,
                    "document_service": db_stats
                },
                "legal_knowledge_base": legal_init_result,
                "current_mode": self.current_mode.value
            }
            
        except Exception as e:
            logger.error(f"Error initializing application: {str(e)}")
            return {
                "status": "error",
                "error": str(e)
            }
    
    def set_mode(self, mode: AppMode):
        """Set the current application mode"""
        self.current_mode = mode
        logger.info(f"Application mode set to: {mode.value}")
    
    async def process_query(self, query: str, mode: Optional[AppMode] = None) -> Dict[str, Any]:
        """Process a user query based on the current or specified mode"""
        if mode:
            self.set_mode(mode)
        
        try:
            if self.current_mode == AppMode.MARKET_INTELLIGENCE:
                return await self._handle_market_intelligence(query)
            elif self.current_mode == AppMode.CRISIS_SIMULATION:
                return await self._handle_crisis_simulation(query)
            elif self.current_mode == AppMode.LEGAL_INQUIRY:
                return await self._handle_legal_inquiry(query)
            else:
                return {
                    "error": f"Unknown mode: {self.current_mode}",
                    "mode": self.current_mode.value
                }
                
        except Exception as e:
            logger.error(f"Error processing query in {self.current_mode.value} mode: {str(e)}")
            return {
                "error": str(e),
                "mode": self.current_mode.value,
                "query": query
            }
    
    async def _handle_market_intelligence(self, query: str) -> Dict[str, Any]:
        """Handle Market Intelligence mode queries"""
        logger.info(f"Processing Market Intelligence query: {query[:100]}...")
        
        try:
            # Extract potential stock symbols from query
            symbols = self._extract_stock_symbols(query)
            
            # Get financial data if symbols found
            financial_data = None
            if symbols:
                financial_data = await self.financial_service.get_market_analysis_data(symbols)
            
            # Get market news for context
            news_data = await self.financial_service.get_market_news("general")
            
            # Generate AI analysis
            ai_response = await self.ai_service.analyze_market_intelligence(query, financial_data)
            
            return {
                "mode": AppMode.MARKET_INTELLIGENCE.value,
                "query": query,
                "response": ai_response.get("response", ""),
                "financial_data": financial_data,
                "market_news": news_data[:5],  # Limit to 5 news items
                "search_results": ai_response.get("search_results", []),
                "grounding_used": ai_response.get("grounding_used", False),
                "disclaimer": self.financial_disclaimer,
                "timestamp": ai_response.get("timestamp")
            }
            
        except Exception as e:
            logger.error(f"Error in Market Intelligence mode: {str(e)}")
            return {
                "mode": AppMode.MARKET_INTELLIGENCE.value,
                "error": str(e),
                "query": query
            }
    
    async def _handle_crisis_simulation(self, query: str) -> Dict[str, Any]:
        """Handle Crisis Simulation mode queries"""
        logger.info(f"Processing Crisis Simulation query: {query[:100]}...")
        
        try:
            # Extract industry and crisis type from query
            industry, crisis_type = self._parse_crisis_query(query)
            
            # Generate crisis scenario with the actual user query
            ai_response = await self.ai_service.generate_crisis_scenario(industry, crisis_type, query)
            
            return {
                "mode": AppMode.CRISIS_SIMULATION.value,
                "query": query,
                "industry": industry,
                "crisis_type": crisis_type,
                "response": ai_response.get("response", ""),
                "search_results": ai_response.get("search_results", []),
                "grounding_used": ai_response.get("grounding_used", False),
                "scenario_framework": self._extract_scenario_framework(ai_response.get("response", "")),
                "timestamp": ai_response.get("timestamp")
            }
            
        except Exception as e:
            logger.error(f"Error in Crisis Simulation mode: {str(e)}")
            return {
                "mode": AppMode.CRISIS_SIMULATION.value,
                "error": str(e),
                "query": query
            }
    
    async def _handle_legal_inquiry(self, query: str) -> Dict[str, Any]:
        """Handle Legal Inquiry mode queries"""
        logger.info(f"Processing Legal Inquiry query: {query[:100]}...")
        
        try:
            # Get relevant legal context from IPC
            legal_context = await self.document_service.get_legal_context(query, self.ai_service)
            
            # Generate AI response with legal context
            ai_response = await self.ai_service.generate_with_grounding(
                prompt=f"""
As a legal information assistant, provide information about: {query}

Please structure your response as follows:

1. **Relevant Legal Provisions**: Specific sections or provisions that apply
2. **Legal Definition**: Clear definition of key legal terms
3. **Applicable Penalties**: Punishments or consequences under the law
4. **Related Sections**: Other relevant provisions or cross-references
5. **Important Notes**: Key considerations or limitations

Base your response on the Indian Penal Code (IPC) and provided legal context. Be precise and cite specific sections when possible.

{self.legal_disclaimer}
""",
                context_documents=legal_context
            )
            
            return {
                "mode": AppMode.LEGAL_INQUIRY.value,
                "query": query,
                "response": ai_response.get("response", ""),
                "legal_context": [
                    {
                        "content": doc["content"][:500] + "..." if len(doc["content"]) > 500 else doc["content"],
                        "source": doc["metadata"].get("source", "Unknown"),
                        "similarity_score": doc["metadata"].get("similarity_score", 0),
                        "chunk_id": doc["metadata"].get("chunk_id", 0)
                    }
                    for doc in legal_context
                ],
                "search_results": ai_response.get("search_results", []),
                "grounding_used": ai_response.get("grounding_used", False),
                "disclaimer": self.legal_disclaimer,
                "timestamp": ai_response.get("timestamp")
            }
            
        except Exception as e:
            logger.error(f"Error in Legal Inquiry mode: {str(e)}")
            return {
                "mode": AppMode.LEGAL_INQUIRY.value,
                "error": str(e),
                "query": query,
                "disclaimer": self.legal_disclaimer
            }
    
    def _extract_stock_symbols(self, query: str) -> List[str]:
        """Extract potential stock symbols from query"""
        # Simple symbol extraction - look for uppercase words that might be symbols
        import re
        
        # Common stock symbol patterns
        symbols = []
        words = query.upper().split()
        
        for word in words:
            # Clean word of punctuation
            clean_word = re.sub(r'[^A-Z]', '', word)
            
            # Check if it looks like a stock symbol (2-5 uppercase letters)
            if 2 <= len(clean_word) <= 5 and clean_word.isalpha():
                symbols.append(clean_word)
        
        # Also check for common company names and map to symbols
        company_symbol_map = {
            "APPLE": "AAPL",
            "MICROSOFT": "MSFT",
            "GOOGLE": "GOOGL",
            "AMAZON": "AMZN",
            "TESLA": "TSLA",
            "META": "META",
            "NVIDIA": "NVDA",
            "NETFLIX": "NFLX"
        }
        
        query_upper = query.upper()
        for company, symbol in company_symbol_map.items():
            if company in query_upper and symbol not in symbols:
                symbols.append(symbol)
        
        return list(set(symbols))  # Remove duplicates
    
    def _parse_crisis_query(self, query: str) -> tuple[str, str]:
        """Parse crisis simulation query to extract industry and crisis type"""
        query_lower = query.lower()
        
        # Extract industry
        industries = [
            "technology", "tech", "fintech", "financial", "healthcare", "pharmaceutical",
            "retail", "automotive", "energy", "manufacturing", "food", "airline",
            "hospitality", "real estate", "media", "telecommunications", "banking"
        ]
        
        industry = "general"
        for ind in industries:
            if ind in query_lower:
                industry = ind
                break
        
        # Extract crisis type
        crisis_types = [
            "data breach", "cybersecurity", "product recall", "supply chain",
            "financial scandal", "leadership crisis", "regulatory", "environmental",
            "PR crisis", "social media", "employee", "customer service", "legal",
            "merger", "acquisition", "pandemic", "natural disaster"
        ]
        
        crisis_type = "general crisis"
        for crisis in crisis_types:
            if crisis in query_lower:
                crisis_type = crisis
                break
        
        return industry, crisis_type
    
    def _extract_scenario_framework(self, response: str) -> Dict[str, str]:
        """Extract structured framework from crisis scenario response"""
        framework = {}
        
        # Simple extraction based on common section headers
        sections = [
            "scenario overview", "stakeholder analysis", "immediate risks",
            "long-term implications", "strategic response", "pr and communication",
            "lessons from history"
        ]
        
        for section in sections:
            # Look for section in response (case-insensitive)
            import re
            pattern = rf"\*\*{re.escape(section)}.*?\*\*:?\s*(.*?)(?=\*\*|\n\n|\Z)"
            match = re.search(pattern, response, re.IGNORECASE | re.DOTALL)
            if match:
                framework[section] = match.group(1).strip()
        
        return framework
    
    def get_mode_descriptions(self) -> Dict[str, str]:
        """Get descriptions of all available modes"""
        return {
            AppMode.MARKET_INTELLIGENCE.value: {
                "title": "Market Intelligence",
                "description": "Real-time financial data analysis, stock information, and market trends using Finnhub API with Google Search grounding.",
                "examples": [
                    "What's the current stock performance of AAPL?",
                    "Analyze the semiconductor industry trends",
                    "Compare Tesla and Ford's financial metrics"
                ]
            },
            AppMode.CRISIS_SIMULATION.value: {
                "title": "Crisis Simulation",
                "description": "Simulate crisis scenarios based on historical cases and generate strategic PR response plans.",
                "examples": [
                    "Simulate a data breach crisis for a fintech company",
                    "Generate PR response for product recall crisis",
                    "Create crisis management plan for supply chain disruption"
                ]
            },
            AppMode.LEGAL_INQUIRY.value: {
                "title": "Legal Inquiry",
                "description": "Query the Indian Penal Code (IPC) knowledge base for legal information and provisions.",
                "examples": [
                    "What are the provisions for fraud under IPC?",
                    "Explain defamation laws in the Indian Penal Code",
                    "What are the penalties for cybercrime under IPC?"
                ],
                "disclaimer": self.legal_disclaimer
            }
        }

# Global app instance
foresight_app = None

def get_foresight_app() -> ForesightApp:
    """Get or create the global Foresight application instance"""
    global foresight_app
    if foresight_app is None:
        foresight_app = ForesightApp()
    return foresight_app
