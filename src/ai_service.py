"""
AI Service module for Foresight Corporate Strategy Co-pilot
Handles Google Gemini AI integration with grounding capabilities using the new Gen AI SDK
"""

import asyncio
import logging
from typing import Optional, Dict, Any, List
import pathlib
from google import genai
from google.genai import types
from config.settings import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GeminiAIService:
    """Service class for Google Gemini AI integration with grounding capabilities using new Gen AI SDK"""
    
    def __init__(self):
        """Initialize Gemini AI service with configuration"""
        self.api_key = config.GOOGLE_API_KEY
        self.model_name = config.GEMINI_MODEL
        self.client = None
        
        if not self.api_key:
            raise ValueError("Google API key not found. Please set GOOGLE_API_KEY in your environment.")
        
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Gemini AI client"""
        try:
            # Configure Gemini AI client
            self.client = genai.Client(api_key=self.api_key)
            
            logger.info(f"Gemini AI client initialized with model: {self.model_name}")
                
        except Exception as e:
            logger.error(f"Failed to initialize Gemini AI service: {str(e)}")
            raise
    
    async def generate_with_grounding(
        self, 
        prompt: str, 
        search_query: Optional[str] = None,
        context_documents: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Generate AI response with optional Google Search grounding and context documents
        
        Args:
            prompt: The user's prompt
            search_query: Optional search query for grounding (if None, uses prompt)
            context_documents: Optional list of context documents from vector DB
            
        Returns:
            Dictionary containing response, sources, and metadata
        """
        try:
            # Prepare tools for grounding
            tools = []
            
            # Add Google Search grounding tool
            grounding_tool = types.Tool(google_search=types.GoogleSearch())
            tools.append(grounding_tool)
            
            # Add context documents to prompt if provided
            enhanced_prompt = prompt
            if context_documents:
                context_text = "\n\n**Relevant Context Documents:**\n"
                for i, doc in enumerate(context_documents, 1):
                    context_text += f"{i}. {doc.get('content', '')[:500]}...\n"
                    if doc.get('source'):
                        context_text += f"   Source: {doc['source']}\n\n"
                
                enhanced_prompt = f"""
{prompt}

Please use the following relevant information to provide an accurate, well-informed response:

{context_text}

Instructions:
- Prioritize the most recent and relevant information
- Cite sources when referencing specific information
- If information conflicts, explain the discrepancies
- Be transparent about the limitations of the available information
"""
            
            # Configure generation with tools
            config_obj = types.GenerateContentConfig(
                tools=tools,
                temperature=0.7,
                max_output_tokens=4096
            ) if tools else types.GenerateContentConfig(
                temperature=0.7,
                max_output_tokens=4096
            )
            
            # Generate response using Gemini
            response = await asyncio.to_thread(
                self.client.models.generate_content,
                model=self.model_name,
                contents=enhanced_prompt,
                config=config_obj
            )
            
            # Extract grounding metadata if available
            grounding_metadata = None
            search_results = []
            
            if response.candidates and len(response.candidates) > 0:
                candidate = response.candidates[0]
                if hasattr(candidate, 'grounding_metadata') and candidate.grounding_metadata:
                    grounding_metadata = candidate.grounding_metadata
                    
                    # Extract search results
                    if hasattr(grounding_metadata, 'grounding_chunks'):
                        for chunk in grounding_metadata.grounding_chunks:
                            if hasattr(chunk, 'web'):
                                search_results.append({
                                    'title': chunk.web.title if hasattr(chunk.web, 'title') else 'No title',
                                    'link': chunk.web.uri if hasattr(chunk.web, 'uri') else 'No link',
                                    'snippet': f"Content from {chunk.web.title}" if hasattr(chunk.web, 'title') else 'No snippet'
                                })
            
            return {
                "response": response.text if response.text else "No response generated",
                "search_results": search_results,
                "context_documents": context_documents or [],
                "enhanced_prompt": enhanced_prompt,
                "grounding_used": bool(grounding_metadata),
                "grounding_metadata": grounding_metadata
            }
            
        except Exception as e:
            logger.error(f"Error generating AI response: {str(e)}")
            return {
                "response": f"I apologize, but I encountered an error while processing your request: {str(e)}",
                "search_results": [],
                "context_documents": [],
                "enhanced_prompt": prompt,
                "grounding_used": False,
                "error": str(e)
            }
    
    async def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a list of texts using text-embedding-004 model"""
        try:
            # For now, we'll use a simple hash-based embedding simulation
            # In a real implementation, you would use the embeddings API
            logger.warning("Using simulated embeddings. Consider implementing proper embeddings API.")
            
            # Simple simulation - in production, use the actual embeddings API
            embeddings = []
            for text in texts:
                # Create a simple hash-based embedding (768 dimensions)
                import hashlib
                text_hash = hashlib.sha256(text.encode()).hexdigest()
                # Convert to numbers and normalize to create embedding-like vector
                embedding = [float(int(text_hash[i:i+2], 16)) / 255.0 for i in range(0, min(len(text_hash), 96), 2)]
                # Pad or truncate to 768 dimensions
                while len(embedding) < 768:
                    embedding.extend(embedding[:min(768-len(embedding), len(embedding))])
                embedding = embedding[:768]
                embeddings.append(embedding)
            
            return embeddings
        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}")
            raise
    
    async def generate_query_embedding(self, query: str) -> List[float]:
        """Generate embedding for a single query"""
        try:
            embeddings = await self.generate_embeddings([query])
            return embeddings[0] if embeddings else []
        except Exception as e:
            logger.error(f"Error generating query embedding: {str(e)}")
            raise
    
    async def generate_crisis_scenario(self, industry: str, crisis_type: str, user_query: str = None) -> Dict[str, Any]:
        """Generate a crisis simulation scenario with historical grounding"""
        
        if user_query and user_query.strip():
            # Use the specific user scenario
            prompt = f"""
As a corporate crisis management consultant, analyze this specific crisis scenario and provide a comprehensive response strategy:

**Crisis Scenario**: {user_query}

Please provide a detailed crisis management analysis including:

1. **Immediate Response Actions**: What should be done in the first 24-48 hours
2. **Stakeholder Management**: Key stakeholders to address and how
3. **Communication Strategy**: Internal and external messaging approach
4. **Legal & Regulatory Considerations**: Compliance requirements and legal risks
5. **Operational Response**: Business continuity and damage control measures
6. **Long-term Recovery Plan**: Steps to rebuild trust and prevent recurrence
7. **Lessons from Similar Cases**: Historical examples and best practices

Focus on practical, actionable guidance that executives can implement immediately.
"""
        else:
            # Fallback to generic scenario
            prompt = f"""
As a corporate strategy consultant, create a detailed crisis simulation scenario for a {industry} company facing a {crisis_type} crisis.

Please provide:

1. **Scenario Overview**: A realistic crisis scenario based on historical precedents
2. **Stakeholder Analysis**: Key stakeholders affected and their concerns
3. **Immediate Risks**: Short-term risks and potential impacts
4. **Long-term Implications**: Potential long-term consequences
5. **Strategic Response Framework**: High-level response strategy
6. **PR and Communication Plan**: Key messaging and communication strategy
7. **Lessons from History**: What similar companies did right/wrong in comparable situations

Make this practical and actionable for corporate decision-makers.
"""
        
        return await self.generate_with_grounding(prompt)
    
    async def analyze_market_intelligence(self, query: str, financial_data: Optional[Dict] = None) -> Dict[str, Any]:
        """Analyze market intelligence with financial data integration"""
        
        prompt = f"""
As a market intelligence analyst, provide a comprehensive analysis for: {query}

Please include:

1. **Market Overview**: Current market conditions and trends
2. **Key Metrics**: Important financial and market indicators
3. **Competitive Landscape**: Major players and market dynamics
4. **Risk Assessment**: Potential risks and opportunities
5. **Strategic Recommendations**: Actionable insights for corporate strategy
6. **Future Outlook**: Predictions and trends to watch

"""
        
        if financial_data:
            prompt += f"\n\nAdditional Financial Data to Consider:\n{financial_data}\n"
        
        return await self.generate_with_grounding(prompt)
    
    async def process_document_with_ai(self, document_path: str, query: str) -> Dict[str, Any]:
        """Process a PDF document using Gemini's native document understanding"""
        try:
            # Check if file exists
            file_path = pathlib.Path(document_path)
            if not file_path.exists():
                raise FileNotFoundError(f"Document not found: {document_path}")
            
            # For PDFs under 20MB, use inline processing
            file_size_mb = file_path.stat().st_size / (1024 * 1024)
            
            if file_size_mb < 20:
                # Use inline PDF processing
                response = await asyncio.to_thread(
                    self.client.models.generate_content,
                    model=self.model_name,
                    contents=[
                        types.Part.from_bytes(
                            data=file_path.read_bytes(),
                            mime_type='application/pdf'
                        ),
                        query
                    ]
                )
            else:
                # Use File API for larger documents
                uploaded_file = await asyncio.to_thread(
                    self.client.files.upload,
                    file=file_path
                )
                
                response = await asyncio.to_thread(
                    self.client.models.generate_content,
                    model=self.model_name,
                    contents=[uploaded_file, query]
                )
            
            return {
                "response": response.text if response.text else "No response generated",
                "document_path": document_path,
                "file_size_mb": file_size_mb,
                "processing_method": "inline" if file_size_mb < 20 else "file_api"
            }
            
        except Exception as e:
            logger.error(f"Error processing document {document_path}: {str(e)}")
            return {
                "response": f"Error processing document: {str(e)}",
                "document_path": document_path,
                "error": str(e)
            }
    
    def get_service_status(self) -> Dict[str, Any]:
        """Get the current status of the AI service"""
        return {
            "gemini_configured": bool(self.client),
            "embeddings_configured": True,  # Using simulated embeddings
            "search_grounding_available": True,  # Built into Gemini now
            "model_name": self.model_name,
            "api_key_configured": bool(self.api_key),
            "document_processing_available": True  # Native PDF support
        }

# Global AI service instance
ai_service = None

def get_ai_service() -> GeminiAIService:
    """Get or create the global AI service instance"""
    global ai_service
    if ai_service is None:
        ai_service = GeminiAIService()
    return ai_service
