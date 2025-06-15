"""
Random Player Strategy for Euchre

This player makes random legal moves and uses probabilistic decision making
for trump bidding. Serves as a baseline for comparing other strategies.
"""

import random
from typing import List, Optional

from euchre import Card, Suit
from player_base import Player


class RandomPlayer(Player):
    """Player that makes random legal moves."""
    
    def choose_card(self, trick, playable_cards: List[Card]) -> Card:
        """Randomly select from available legal plays."""
        return random.choice(playable_cards)
    
    def should_order_trump(self, turned_card: Card, position: int, dealer: int) -> bool:
        """Random player - 30% chance to order trump."""
        return random.random() < 0.3
    
    def choose_trump_suit(self, position: int, dealer: int, passed_card: Card) -> Optional[Suit]:
        """Random player - 25% chance to name trump."""
        if random.random() < 0.25:
            available_suits = [suit for suit in Suit if suit != passed_card.suit]
            return random.choice(available_suits)
        return None