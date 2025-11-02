"""Basic tests for Market Analyst application"""

import pytest
from app.config import settings
from app.utils.taxonomies import validate_sector, get_sector_etf
from app.utils.validators import is_valid_ticker, validate_ticker
from app.utils.deduplication import hash_article, compute_similarity
from datetime import datetime


class TestConfig:
    """Test configuration"""
    
    def test_settings_loaded(self):
        """Test that settings load correctly"""
        assert settings.database_name is not None
        assert settings.ollama_model is not None


class TestTaxonomies:
    """Test sector taxonomies"""
    
    def test_validate_sector_valid(self):
        """Test validation of valid sector"""
        is_valid, normalized = validate_sector("Technology")
        assert is_valid
        assert normalized == "Information Technology"
    
    def test_validate_sector_invalid(self):
        """Test validation of invalid sector"""
        is_valid, normalized = validate_sector("InvalidSector")
        assert not is_valid
        assert normalized is None
    
    def test_get_sector_etf(self):
        """Test getting sector ETF"""
        etf = get_sector_etf("Information Technology")
        assert etf == "XLK"


class TestValidators:
    """Test validators"""
    
    def test_is_valid_ticker_valid(self):
        """Test valid ticker"""
        assert is_valid_ticker("NVDA")
        assert is_valid_ticker("AAPL")
    
    def test_is_valid_ticker_invalid(self):
        """Test invalid ticker"""
        assert not is_valid_ticker("A")  # Too generic
        assert not is_valid_ticker("AI")  # Abbreviation
        assert not is_valid_ticker("123")  # Numbers
    
    def test_validate_ticker_with_context(self):
        """Test ticker validation with context"""
        context = "NVDA stock price jumped 5% today"
        is_valid, normalized, confidence = validate_ticker("NVDA", context)
        
        assert is_valid
        assert normalized == "NVDA"
        assert confidence > 0.5


class TestDeduplication:
    """Test deduplication utilities"""
    
    def test_hash_article(self):
        """Test article hashing"""
        title = "NVIDIA Reports Strong Earnings"
        source = "newsapi"
        date = datetime(2024, 1, 15)
        
        hash1 = hash_article(title, source, date)
        hash2 = hash_article(title, source, date)
        
        # Same input should produce same hash
        assert hash1 == hash2
        
        # Different input should produce different hash
        hash3 = hash_article("Different Title", source, date)
        assert hash1 != hash3
    
    def test_compute_similarity(self):
        """Test similarity computation"""
        text1 = "NVIDIA reports strong quarterly earnings"
        text2 = "NVIDIA reports strong quarterly earnings"
        text3 = "Apple announces new iPhone"
        
        # Identical texts
        sim1 = compute_similarity(text1, text2)
        assert sim1 > 0.95
        
        # Different texts
        sim2 = compute_similarity(text1, text3)
        assert sim2 < 0.5


@pytest.mark.asyncio
class TestAsyncComponents:
    """Test async components (requires running services)"""
    
    async def test_placeholder(self):
        """Placeholder for async tests"""
        # These would require MongoDB and Ollama to be running
        # Skip for now
        pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

