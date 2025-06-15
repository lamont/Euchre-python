"""
Minimum Win Player Strategy for Euchre

This player attempts to take tricks with the minimum possible card,
conserving high cards for later. Uses aggressive trump bidding based
on trump card count rather than point values.
"""

from typing import List, Optional

from euchre import Card, Suit
from player_base import Player


class MinWinPlayer(Player):
    """Player that attempts to take tricks with minimum possible card."""
    
    def choose_card(self, trick, playable_cards: List[Card]) -> Card:
        """Choose minimum card needed to win, or lowest card if can't win."""
        if len(trick.cards_played) == 0:
            # Leading - play lowest card
            return min(playable_cards, key=lambda c: self._card_value(c, trick.trump_suit))
        
        # Find minimum card that can win the trick
        current_winner = self._get_current_winning_card(trick)
        winning_cards = [card for card in playable_cards 
                        if current_winner and self._can_beat_card(card, current_winner, trick)]
        
        if winning_cards:
            # Play lowest winning card
            return min(winning_cards, key=lambda c: self._card_value(c, trick.trump_suit))
        else:
            # Can't win - play lowest card
            return min(playable_cards, key=lambda c: self._card_value(c, trick.trump_suit))
    
    def _get_current_winning_card(self, trick) -> Optional[Card]:
        """Get the card currently winning the trick."""
        if not trick.cards_played:
            return None
        
        winning_card = trick.cards_played[0][1]
        for _, card in trick.cards_played[1:]:
            if trick._card_beats(card, winning_card):
                winning_card = card
        return winning_card
    
    def _can_beat_card(self, my_card: Card, their_card: Card, trick) -> bool:
        """Check if my_card can beat their_card in this trick context."""
        return trick._card_beats(my_card, their_card)
    
    def _card_value(self, card: Card, trump_suit: Optional[Suit]) -> int:
        """Get numeric value for card comparison."""
        if trump_suit and card.is_trump(trump_suit):
            return card.trump_value(trump_suit)
        return card.rank.numeric_value
    
    def should_order_trump(self, turned_card: Card, position: int, dealer: int) -> bool:
        """MinWin player - more aggressive than HighCard, looks for any trump."""
        trump_count = sum(1 for card in self.hand.cards if card.is_trump(turned_card.suit))
        
        # Add the turned card to trump count if partner is dealer
        if (position + 2) % 4 == dealer:
            trump_count += 1
        
        # More aggressive - orders with 2+ trump cards
        return trump_count >= 2
    
    def choose_trump_suit(self, position: int, dealer: int, passed_card: Card) -> Optional[Suit]:
        """MinWin player - chooses suit with most trump cards."""
        best_suit = None
        best_count = 1  # Need at least 2 trump
        
        for suit in Suit:
            if suit != passed_card.suit:
                trump_count = sum(1 for card in self.hand.cards if card.is_trump(suit))
                if trump_count > best_count:
                    best_count = trump_count
                    best_suit = suit
        
        return best_suit
    
    def discard_card(self, trump_suit: Suit) -> Card:
        """MinWin player - discard highest non-trump card to save low cards."""
        non_trump = [card for card in self.hand.cards if not card.is_trump(trump_suit)]
        if non_trump:
            # Discard highest non-trump to keep low cards for later
            return max(non_trump, key=lambda c: c.rank.numeric_value)
        else:
            # All trump - discard lowest trump
            return min(self.hand.cards, key=lambda c: c.trump_value(trump_suit))