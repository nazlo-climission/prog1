"""API client для prediction markets."""

import requests
from typing import Optional, Dict, Any
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.logger import get_logger
from config import API_TIMEOUT, API_RETRIES

logger = get_logger(__name__)


class APIClient:
    """Клієнт для роботи з API prediction markets."""
    
    def __init__(self, base_url: str, timeout: int = API_TIMEOUT, retries: int = API_RETRIES):
        """
        Ініціалізація API клієнта.
        
        Args:
            base_url: Базовий URL API
            timeout: Timeout запиту в секундах
            retries: Кількість спроб повторного запиту
        """
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.retries = retries
        self.session = requests.Session()
    
    def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """
        GET запит до API.
        
        Args:
            endpoint: API endpoint (з '/') 
            params: Query параметри
            
        Returns:
            Відповідь JSON або None у випадку помилки
        """
        url = f"{self.base_url}{endpoint}"
        
        for attempt in range(self.retries):
            try:
                logger.debug(f"GET {url} (attempt {attempt + 1}/{self.retries})")
                response = self.session.get(url, params=params, timeout=self.timeout)
                response.raise_for_status()
                
                logger.debug(f"Response status: {response.status_code}")
                return response.json()
                
            except requests.exceptions.Timeout:
                logger.warning(f"Timeout при запиті до {url}")
                if attempt == self.retries - 1:
                    logger.error(f"Failed after {self.retries} retries")
                    return None
                    
            except requests.exceptions.ConnectionError:
                logger.warning(f"Connection error до {url}")
                if attempt == self.retries - 1:
                    logger.error(f"Connection failed after {self.retries} retries")
                    return None
                    
            except requests.exceptions.HTTPError as e:
                logger.error(f"HTTP error {e.response.status_code}: {e}")
                return None
                
            except requests.exceptions.RequestException as e:
                logger.error(f"Request error: {str(e)}")
                return None
                
            except ValueError:
                logger.error("Invalid JSON response from API")
                return None
        
        return None
    
    def close(self):
        """Закрити сесію."""
        self.session.close()
    
    def __enter__(self):
        """Context manager enter."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
