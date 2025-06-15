"""
Base Player class for euchre game simulation.

This module contains the abstract Player class that all player strategies inherit from.
"""

import random
from abc import ABC, abstractmethod
from typing import Optional

from euchre import Card, Hand, Suit


class Player(ABC):
    """Base class for all euchre players."""
    
    def __init__(self, name: str, player_id: int):
        self.name = name
        self.player_id = player_id
        self.hand = Hand()
    
    @abstractmethod
    def choose_card(self, trick, playable_cards) -> Card:
        """Choose which card to play from the available options."""
        pass
    
    def should_order_trump(self, turned_card: Card, position: int, dealer: int) -> bool:
        """Decide whether to order the dealer to pick up the turned card (make it trump)."""
        # Default implementation - simple random decision
        return random.random() < 0.3
    
    def choose_trump_suit(self, position: int, dealer: int, passed_card: Card) -> Optional[Suit]:
        """Choose a trump suit if the turned card was passed on."""
        # Default implementation - simple random choice or pass
        if random.random() < 0.25:
            # Choose a random suit that isn't the passed card's suit
            available_suits = [suit for suit in Suit if suit != passed_card.suit]
            return random.choice(available_suits)
        return None
    
    def discard_card(self, trump_suit: Suit) -> Card:
        """Choose which card to discard when dealer picks up trump card."""
        # Default implementation - discard lowest non-trump card
        non_trump = [card for card in self.hand.cards if not card.is_trump(trump_suit)]
        if non_trump:
            return min(non_trump, key=lambda c: c.rank.numeric_value)
        else:
            # All trump - discard lowest trump
            return min(self.hand.cards, key=lambda c: c.trump_value(trump_suit))
    
    def __str__(self) -> str:
        return self.name