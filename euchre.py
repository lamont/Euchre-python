"""
Euchre Card Game Simulator

This module contains the core data classes for simulating a game of euchre.
Euchre is played with 24 cards (9, 10, J, Q, K, A of each suit).
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Set
import random


class Suit(Enum):
    """Represents the four suits in a deck of cards."""
    HEARTS = "H"
    DIAMONDS = "D"
    CLUBS = "C"
    SPADES = "S"


class Rank(Enum):
    """Represents the ranks used in euchre (9 through Ace)."""
    NINE = (9, "9")
    TEN = (10, "10")
    JACK = (11, "J")
    QUEEN = (12, "Q")
    KING = (13, "K")
    ACE = (14, "A")
    
    def __init__(self, numeric_value, symbol):
        self.numeric_value = numeric_value
        self.symbol = symbol


@dataclass
class Card:
    """
    Represents a single playing card.
    
    In euchre, card rankings change based on trump suit:
    - Right bower: Jack of trump suit (highest trump)
    - Left bower: Jack of same color as trump (second highest trump)
    - Other trump cards in order: A, K, Q, 10, 9
    - Non-trump cards in order: A, K, Q, J, 10, 9
    """
    suit: Suit
    rank: Rank
    
    def __str__(self) -> str:
        return f"{self.rank.symbol}{self.suit.value}"
    
    def __repr__(self) -> str:
        return f"Card({self.suit.name}, {self.rank.name})"
    
    def is_trump(self, trump_suit: Suit) -> bool:
        """
        Determines if this card is trump given the trump suit.
        
        Args:
            trump_suit: The suit that is currently trump
            
        Returns:
            True if this card is trump (including left bower)
        """
        # Right bower (Jack of trump suit)
        if self.suit == trump_suit and self.rank == Rank.JACK:
            return True
            
        # Left bower (Jack of same color as trump)
        if self.rank == Rank.JACK and self._same_color_as(trump_suit):
            return True
            
        # Regular trump cards
        if self.suit == trump_suit and self.rank != Rank.JACK:
            return True
            
        return False
    
    def _same_color_as(self, suit: Suit) -> bool:
        """Check if this card's suit is the same color as the given suit."""
        red_suits = {Suit.HEARTS, Suit.DIAMONDS}
        black_suits = {Suit.CLUBS, Suit.SPADES}
        
        if suit in red_suits:
            return self.suit in red_suits
        else:
            return self.suit in black_suits
    
    def trump_value(self, trump_suit: Suit) -> int:
        """
        Get the trump ordering value for this card.
        Higher values win tricks when trump is involved.
        
        Returns:
            Integer value for trump comparison (higher wins)
        """
        if not self.is_trump(trump_suit):
            return 0  # Non-trump cards have no trump value
            
        # Right bower (Jack of trump suit) - highest
        if self.suit == trump_suit and self.rank == Rank.JACK:
            return 20
            
        # Left bower (Jack of same color) - second highest  
        if self.rank == Rank.JACK and self._same_color_as(trump_suit):
            return 19
            
        # Regular trump cards in order: A, K, Q, 10, 9
        trump_order = {
            Rank.ACE: 18,
            Rank.KING: 17,
            Rank.QUEEN: 16,
            Rank.TEN: 15,
            Rank.NINE: 14
        }
        
        return trump_order.get(self.rank, 0)


@dataclass
class Deck:
    """
    Represents a euchre deck of 24 cards.
    Contains 9, 10, J, Q, K, A of each suit.
    """
    cards: List[Card] = field(default_factory=list)
    
    def __post_init__(self):
        """Initialize the deck with all 24 euchre cards if empty."""
        if not self.cards:
            self.cards = self._create_euchre_deck()
    
    def _create_euchre_deck(self) -> List[Card]:
        """Create a standard 24-card euchre deck."""
        deck = []
        for suit in Suit:
            for rank in Rank:
                deck.append(Card(suit, rank))
        return deck
    
    def shuffle(self) -> None:
        """Shuffle the deck randomly."""
        random.shuffle(self.cards)
    
    def deal_card(self) -> Optional[Card]:
        """
        Deal one card from the top of the deck.
        
        Returns:
            The dealt card, or None if deck is empty
        """
        if self.cards:
            return self.cards.pop()
        return None
    
    def cards_remaining(self) -> int:
        """Return the number of cards left in the deck."""
        return len(self.cards)
    
    def is_empty(self) -> bool:
        """Check if the deck is empty."""
        return len(self.cards) == 0


@dataclass
class Hand:
    """
    Represents a player's hand of cards.
    In euchre, each player typically holds 5 cards.
    """
    cards: List[Card] = field(default_factory=list)
    
    def add_card(self, card: Card) -> None:
        """Add a card to this hand."""
        self.cards.append(card)
    
    def remove_card(self, card: Card) -> bool:
        """
        Remove a specific card from this hand.
        
        Args:
            card: The card to remove
            
        Returns:
            True if card was found and removed, False otherwise
        """
        try:
            self.cards.remove(card)
            return True
        except ValueError:
            return False
    
    def play_card(self, index: int) -> Optional[Card]:
        """
        Play a card by index and remove it from hand.
        
        Args:
            index: Index of card to play (0-based)
            
        Returns:
            The played card, or None if index is invalid
        """
        if 0 <= index < len(self.cards):
            return self.cards.pop(index)
        return None
    
    def has_suit(self, suit: Suit, trump_suit: Optional[Suit] = None) -> bool:
        """
        Check if this hand contains any cards of the given suit.
        
        Args:
            suit: The suit to check for
            trump_suit: Current trump suit (affects Jack classification)
            
        Returns:
            True if hand contains at least one card of the suit
        """
        for card in self.cards:
            # Handle trump suit logic for Jacks
            if trump_suit and card.rank == Rank.JACK:
                if card.is_trump(trump_suit) and suit == trump_suit:
                    return True
                elif not card.is_trump(trump_suit) and suit == card.suit:
                    return True
            else:
                if card.suit == suit:
                    return True
        return False
    
    def get_playable_cards(self, led_suit: Optional[Suit], trump_suit: Optional[Suit] = None) -> List[Card]:
        """
        Get all cards that can legally be played given the suit led.
        
        Args:
            led_suit: The suit that was led (None if leading)
            trump_suit: Current trump suit
            
        Returns:
            List of cards that can be played
        """
        # If leading the trick, can play any card
        if led_suit is None:
            return self.cards.copy()
        
        # Must follow suit if possible
        following_cards = []
        for card in self.cards:
            # Check if card matches the led suit
            if trump_suit and led_suit == trump_suit:
                # Led suit is trump - must follow with trump if possible
                if card.is_trump(trump_suit):
                    following_cards.append(card)
            else:
                # Led suit is not trump
                if card.suit == led_suit and not (trump_suit and card.is_trump(trump_suit)):
                    following_cards.append(card)
        
        # If can follow suit, must do so
        if following_cards:
            return following_cards
        
        # Otherwise can play any card
        return self.cards.copy()
    
    def size(self) -> int:
        """Return the number of cards in this hand."""
        return len(self.cards)
    
    def is_empty(self) -> bool:
        """Check if this hand is empty."""
        return len(self.cards) == 0
    
    def __str__(self) -> str:
        return f"Hand({', '.join(str(card) for card in self.cards)})"


@dataclass
class Trick:
    """
    Represents a single trick being played.
    In euchre, each trick consists of 4 cards (one from each player).
    """
    cards_played: List[tuple[int, Card]] = field(default_factory=list)  # (player_id, card)
    led_suit: Optional[Suit] = None
    trump_suit: Optional[Suit] = None
    
    def play_card(self, player_id: int, card: Card) -> None:
        """
        Add a card to this trick.
        
        Args:
            player_id: ID of the player playing the card (0-3)
            card: The card being played
        """
        self.cards_played.append((player_id, card))
        
        # Set the led suit for the first card
        if len(self.cards_played) == 1:
            if self.trump_suit and card.is_trump(self.trump_suit):
                self.led_suit = self.trump_suit
            else:
                self.led_suit = card.suit
    
    def get_winner(self) -> Optional[int]:
        """
        Determine the winner of this trick.
        
        Returns:
            Player ID of the winner, or None if trick is incomplete
        """
        if len(self.cards_played) != 4:
            return None
        
        winning_player = self.cards_played[0][0]
        winning_card = self.cards_played[0][1]
        
        for player_id, card in self.cards_played[1:]:
            if self._card_beats(card, winning_card):
                winning_player = player_id
                winning_card = card
        
        return winning_player
    
    def _card_beats(self, card1: Card, card2: Card) -> bool:
        """
        Determine if card1 beats card2 in this trick.
        
        Args:
            card1: The potentially winning card
            card2: The card to compare against
            
        Returns:
            True if card1 beats card2
        """
        if not self.trump_suit:
            # No trump - highest card of led suit wins
            if card1.suit == self.led_suit and card2.suit == self.led_suit:
                return card1.rank.numeric_value > card2.rank.numeric_value
            elif card1.suit == self.led_suit:
                return True
            else:
                return False
        
        # Trump is in play
        card1_trump = card1.is_trump(self.trump_suit)
        card2_trump = card2.is_trump(self.trump_suit)
        
        # Trump always beats non-trump
        if card1_trump and not card2_trump:
            return True
        elif card2_trump and not card1_trump:
            return False
        elif card1_trump and card2_trump:
            # Both trump - compare trump values
            return card1.trump_value(self.trump_suit) > card2.trump_value(self.trump_suit)
        else:
            # Neither trump - must follow led suit rules
            if card1.suit == self.led_suit and card2.suit == self.led_suit:
                return card1.rank.numeric_value > card2.rank.numeric_value
            elif card1.suit == self.led_suit:
                return True
            else:
                return False
    
    def is_complete(self) -> bool:
        """Check if this trick has all 4 cards played."""
        return len(self.cards_played) == 4
    
    def reset(self) -> None:
        """Reset this trick for a new round."""
        self.cards_played.clear()
        self.led_suit = None


@dataclass
class Score:
    """
    Represents the score in a euchre game.
    Euchre is typically played to 10 points.
    """
    team1_score: int = 0
    team2_score: int = 0
    target_score: int = 10
    
    def add_points(self, team: int, points: int) -> None:
        """
        Add points to a team's score.
        
        Args:
            team: Team number (1 or 2)
            points: Points to add (1-4 in euchre)
        """
        if team == 1:
            self.team1_score += points
        elif team == 2:
            self.team2_score += points
    
    def get_winner(self) -> Optional[int]:
        """
        Check if a team has won the game.
        
        Returns:
            Winning team number (1 or 2), or None if game continues
        """
        if self.team1_score >= self.target_score:
            return 1
        elif self.team2_score >= self.target_score:
            return 2
        return None
    
    def is_game_over(self) -> bool:
        """Check if the game is over."""
        return self.get_winner() is not None
    
    def reset(self) -> None:
        """Reset the score to start a new game."""
        self.team1_score = 0
        self.team2_score = 0
    
    def __str__(self) -> str:
        return f"Score: Team 1: {self.team1_score}, Team 2: {self.team2_score}"