"""围棋核心模块"""
from .engine import GoGame
from .ai import GoAI

__version__ = "1.0.0"
__all__ = ["GoGame", "GoAI"]