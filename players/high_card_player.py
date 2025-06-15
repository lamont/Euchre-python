"""
High Card Player Strategy for Euchre

This player focuses on playing high-value cards and uses sophisticated 
point-based hand evaluation for trump bidding decisions.
"""

from typing import List, Optional

from euchre import Card, Suit, Rank
from player_base import Player


class HighCardPlayer(Player):
    """Player that always plays the highest card available."""
    
    def choose_card(self, trick, playable_cards: List[Card]) -> Card:
        """Select the highest available card considering trump."""
        # Find highest card by rank value, considering trump
        best_card = playable_cards[0]
        for card in playable_cards[1:]:
            if self._card_is_higher(card, best_card, trick.trump_suit):
                best_card = card
        return best_card
    
    def _card_is_higher(self, card1: Card, card2: Card, trump_suit: Optional[Suit]) -> bool:
        """Check if card1 is higher than card2."""
        if trump_suit:
            card1_trump = card1.is_trump(trump_suit)
            card2_trump = card2.is_trump(trump_suit)
            
            if card1_trump and not card2_trump:
                return True
            elif card2_trump and not card1_trump:
                return False
            elif card1_trump and card2_trump:
                return card1.trump_value(trump_suit) > card2.trump_value(trump_suit)
        
        return card1.rank.numeric_value > card2.rank.numeric_value
    
    def _calculate_hand_strength(self, trump_suit: Suit) -> int:
        """Calculate point value of hand for trump bidding."""
        points = 0
        for card in self.hand.cards:
            if card.is_trump(trump_suit):
                # Trump cards worth more
                if card.rank == Rank.JACK and card.suit == trump_suit:
                    points += 20  # Right bower
                elif card.rank == Rank.JACK and card._same_color_as(trump_suit):
                    points += 19  # Left bower
                elif card.rank == Rank.ACE:
                    points += 14
                elif card.rank == Rank.KING:
                    points += 13
                elif card.rank == Rank.QUEEN:
                    points += 12
                else:
                    points += card.rank.numeric_value
            else:
                # Non-trump aces and face cards
                if card.rank in [Rank.ACE, Rank.KING, Rank.QUEEN]:
                    points += card.rank.numeric_value // 2
        return points
    
    def should_order_trump(self, turned_card: Card, position: int, dealer: int) -> bool:
        """HighCard player - orders trump if hand strength exceeds threshold."""
        hand_strength = self._calculate_hand_strength(turned_card.suit)
        
        # Add bonus if partner is dealer (they'll get the turned card)
        if (position + 2) % 4 == dealer:
            hand_strength += 5
            
        # Threshold varies by position
        threshold = 18 if position == dealer else 16
        return hand_strength >= threshold
    
    def choose_trump_suit(self, position: int, dealer: int, passed_card: Card) -> Optional[Suit]:
        """HighCard player - chooses suit with highest hand strength."""
        best_suit = None
        best_strength = 15  # Minimum threshold
        
        for suit in Suit:
            if suit != passed_card.suit:
                strength = self._calculate_hand_strength(suit)
                if strength > best_strength:
                    best_strength = strength
                    best_suit = suit
        
        return best_suit
    
    def discard_card(self, trump_suit: Suit) -> Card:
        """HighCard player - discard lowest value card."""
        # Calculate value for each card
        card_values = []
        for card in self.hand.cards:
            if card.is_trump(trump_suit):
                value = card.trump_value(trump_suit)
            else:
                value = card.rank.numeric_value
            card_values.append((card, value))
        
        # Return card with lowest value
        return min(card_values, key=lambda x: x[1])[0]