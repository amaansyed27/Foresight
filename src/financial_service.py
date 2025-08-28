"""
Financial Data Service module for Foresight Corporate Strategy Co-pilot
Handles Finnhub API integration for market intelligence
"""

import asyncio
import logging
from typing import Optional, Dict, Any, List
import requests
import finnhub
from datetime import datetime, timedelta
from config.settings import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FinancialDataService:
    """Service class for financial data retrieval using Finnhub API"""
    
    def __init__(self):
        """Initialize Finnhub client"""
        self.api_key = config.FINNHUB_API_KEY
        self.client = None
        
        if not self.api_key:
            logger.warning("Finnhub API key not found. Financial data features will be limited.")
            return
        
        try:
            self.client = finnhub.Client(api_key=self.api_key)
            logger.info("Finnhub client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Finnhub client: {str(e)}")
    
    async def get_stock_quote(self, symbol: str) -> Dict[str, Any]:
        """Get real-time stock quote for a symbol"""
        if not self.client:
            return {"error": "Finnhub client not initialized"}
        
        try:
            quote = await asyncio.to_thread(self.client.quote, symbol)
            return {
                "symbol": symbol,
                "current_price": quote.get('c', 0),
                "change": quote.get('d', 0),
                "percent_change": quote.get('dp', 0),
                "high": quote.get('h', 0),
                "low": quote.get('l', 0),
                "open": quote.get('o', 0),
                "previous_close": quote.get('pc', 0),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Error fetching stock quote for {symbol}: {str(e)}")
            return {"error": f"Failed to fetch stock quote: {str(e)}"}
    
    async def get_company_profile(self, symbol: str) -> Dict[str, Any]:
        """Get company profile information"""
        if not self.client:
            return {"error": "Finnhub client not initialized"}
        
        try:
            profile = await asyncio.to_thread(self.client.company_profile2, symbol=symbol)
            return {
                "symbol": symbol,
                "name": profile.get('name', ''),
                "country": profile.get('country', ''),
                "currency": profile.get('currency', ''),
                "exchange": profile.get('exchange', ''),
                "industry": profile.get('finnhubIndustry', ''),
                "ipo": profile.get('ipo', ''),
                "market_cap": profile.get('marketCapitalization', 0),
                "shares_outstanding": profile.get('shareOutstanding', 0),
                "website": profile.get('weburl', ''),
                "logo": profile.get('logo', ''),
                "phone": profile.get('phone', ''),
                "description": profile.get('description', '')
            }
        except Exception as e:
            logger.error(f"Error fetching company profile for {symbol}: {str(e)}")
            return {"error": f"Failed to fetch company profile: {str(e)}"}
    
    async def get_financial_metrics(self, symbol: str) -> Dict[str, Any]:
        """Get basic financial metrics for a company"""
        if not self.client:
            return {"error": "Finnhub client not initialized"}
        
        try:
            metrics = await asyncio.to_thread(self.client.company_basic_financials, symbol, 'all')
            return {
                "symbol": symbol,
                "metrics": metrics.get('metric', {}),
                "series": metrics.get('series', {}),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Error fetching financial metrics for {symbol}: {str(e)}")
            return {"error": f"Failed to fetch financial metrics: {str(e)}"}
    
    async def get_market_news(self, category: str = "general", min_id: str = "0") -> List[Dict[str, Any]]:
        """Get market news by category"""
        if not self.client:
            return [{"error": "Finnhub client not initialized"}]
        
        try:
            news = await asyncio.to_thread(self.client.general_news, category, min_id=min_id)
            return [
                {
                    "id": article.get('id', ''),
                    "headline": article.get('headline', ''),
                    "summary": article.get('summary', ''),
                    "source": article.get('source', ''),
                    "url": article.get('url', ''),
                    "datetime": datetime.fromtimestamp(article.get('datetime', 0)).isoformat() if article.get('datetime') else '',
                    "category": category,
                    "image": article.get('image', ''),
                    "related": article.get('related', '')
                }
                for article in news[:10]  # Limit to 10 articles
            ]
        except Exception as e:
            logger.error(f"Error fetching market news: {str(e)}")
            return [{"error": f"Failed to fetch market news: {str(e)}"}]
    
    async def get_company_news(self, symbol: str, from_date: str = None, to_date: str = None) -> List[Dict[str, Any]]:
        """Get company-specific news"""
        if not self.client:
            return [{"error": "Finnhub client not initialized"}]
        
        # Default to last 30 days if no dates provided
        if not from_date or not to_date:
            to_date = datetime.now().strftime('%Y-%m-%d')
            from_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        
        try:
            news = await asyncio.to_thread(self.client.company_news, symbol, _from=from_date, to=to_date)
            return [
                {
                    "id": article.get('id', ''),
                    "headline": article.get('headline', ''),
                    "summary": article.get('summary', ''),
                    "source": article.get('source', ''),
                    "url": article.get('url', ''),
                    "datetime": datetime.fromtimestamp(article.get('datetime', 0)).isoformat() if article.get('datetime') else '',
                    "symbol": symbol,
                    "image": article.get('image', ''),
                    "related": article.get('related', '')
                }
                for article in news[:10]  # Limit to 10 articles
            ]
        except Exception as e:
            logger.error(f"Error fetching company news for {symbol}: {str(e)}")
            return [{"error": f"Failed to fetch company news: {str(e)}"}]
    
    async def search_stocks(self, query: str) -> List[Dict[str, Any]]:
        """Search for stocks by symbol or company name"""
        if not self.client:
            return [{"error": "Finnhub client not initialized"}]
        
        try:
            results = await asyncio.to_thread(self.client.symbol_lookup, query)
            return [
                {
                    "symbol": result.get('symbol', ''),
                    "description": result.get('description', ''),
                    "display_symbol": result.get('displaySymbol', ''),
                    "type": result.get('type', '')
                }
                for result in results.get('result', [])[:10]  # Limit to 10 results
            ]
        except Exception as e:
            logger.error(f"Error searching stocks with query '{query}': {str(e)}")
            return [{"error": f"Failed to search stocks: {str(e)}"}]
    
    async def get_market_analysis_data(self, symbols: List[str]) -> Dict[str, Any]:
        """Get comprehensive market analysis data for multiple symbols"""
        if not symbols:
            return {"error": "No symbols provided"}
        
        analysis_data = {
            "symbols": symbols,
            "quotes": {},
            "profiles": {},
            "metrics": {},
            "timestamp": datetime.now().isoformat()
        }
        
        # Fetch data for each symbol
        for symbol in symbols:
            try:
                # Get quote data
                quote_data = await self.get_stock_quote(symbol)
                if "error" not in quote_data:
                    analysis_data["quotes"][symbol] = quote_data
                
                # Get profile data
                profile_data = await self.get_company_profile(symbol)
                if "error" not in profile_data:
                    analysis_data["profiles"][symbol] = profile_data
                
                # Get financial metrics
                metrics_data = await self.get_financial_metrics(symbol)
                if "error" not in metrics_data:
                    analysis_data["metrics"][symbol] = metrics_data
                
                # Add small delay to avoid rate limiting
                await asyncio.sleep(0.1)
                
            except Exception as e:
                logger.error(f"Error fetching data for symbol {symbol}: {str(e)}")
                analysis_data["quotes"][symbol] = {"error": str(e)}
        
        return analysis_data
    
    def get_service_status(self) -> Dict[str, Any]:
        """Get the current status of the financial data service"""
        return {
            "client_initialized": bool(self.client),
            "api_key_configured": bool(self.api_key),
            "service_available": bool(self.client and self.api_key)
        }

# Global financial service instance
financial_service = None

def get_financial_service() -> FinancialDataService:
    """Get or create the global financial service instance"""
    global financial_service
    if financial_service is None:
        financial_service = FinancialDataService()
    return financial_service
