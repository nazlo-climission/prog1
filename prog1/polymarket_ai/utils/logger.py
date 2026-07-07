"""Logger utility."""

import logging
from typing import Optional
from config import LOG_LEVEL, LOG_FORMAT


class LoggerFactory:
    """Factory для створення налаштованих логерів."""
    
    _loggers: dict = {}
    
    @staticmethod
    def get_logger(name: str) -> logging.Logger:
        """
        Отримати або створити логер.
        
        Args:
            name: Ім'я логера (зазвичай __name__)
            
        Returns:
            Налаштований логер
        """
        if name in LoggerFactory._loggers:
            return LoggerFactory._loggers[name]
        
        logger = logging.getLogger(name)
        
        # Уникнути дублювання обробників
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(LOG_FORMAT)
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            logger.setLevel(LOG_LEVEL)
        
        LoggerFactory._loggers[name] = logger
        return logger


def get_logger(name: str) -> logging.Logger:
    """Зручна функція для отримання логера."""
    return LoggerFactory.get_logger(name)
