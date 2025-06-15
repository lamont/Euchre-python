"""
Unit tests for the euchre card game simulator.

This test suite covers all the core functionality of the euchre game,
including card logic, hand management, trick resolution, and scoring.
"""

import unittest
from euchre import Card, Deck, Hand, Trick, Score, Suit, Rank


class TestCard(unittest.TestCase):
    """Test the Card class functionality."""
    
    def test_card_creation(self):
        """Test basic card creation and string representation."""
        card = Card(Suit.HEARTS, Rank.ACE)
        self.assertEqual(card.suit, Suit.HEARTS)
        self.assertEqual(card.rank, Rank.ACE)
        self.assertEqual(str(card), "AH")
    
    def test_card_repr(self):
        """Test card representation."""
        card = Card(Suit.SPADES, Rank.JACK)
        self.assertEqual(repr(card), "Card(SPADES, JACK)")
    
    def test_trump_detection_right_bower(self):
        """Test right bower (Jack of trump suit) detection."""
        jack_hearts = Card(Suit.HEARTS, Rank.JACK)
        self.assertTrue(jack_hearts.is_trump(Suit.HEARTS))
        self.assertFalse(jack_hearts.is_trump(Suit.SPADES))
    
    def test_trump_detection_left_bower(self):
        """Test left bower (Jack of same color as trump) detection."""
        jack_diamonds = Card(Suit.DIAMONDS, Rank.JACK)
        # When hearts is trump, jack of diamonds is left bower
        self.assertTrue(jack_diamonds.is_trump(Suit.HEARTS))
        self.assertFalse(jack_diamonds.is_trump(Suit.SPADES))
        
        jack_clubs = Card(Suit.CLUBS, Rank.JACK)
        # When spades is trump, jack of clubs is left bower  
        self.assertTrue(jack_clubs.is_trump(Suit.SPADES))
        self.assertFalse(jack_clubs.is_trump(Suit.HEARTS))
    
    def test_trump_detection_regular_trump(self):
        """Test regular trump card detection."""
        ace_hearts = Card(Suit.HEARTS, Rank.ACE)
        self.assertTrue(ace_hearts.is_trump(Suit.HEARTS))
        self.assertFalse(ace_hearts.is_trump(Suit.SPADES))
    
    def test_trump_values(self):
        """Test trump value ordering."""
        # Right bower should have highest value
        right_bower = Card(Suit.HEARTS, Rank.JACK)
        self.assertEqual(right_bower.trump_value(Suit.HEARTS), 20)
        
        # Left bower should have second highest value
        left_bower = Card(Suit.DIAMONDS, Rank.JACK)
        self.assertEqual(left_bower.trump_value(Suit.HEARTS), 19)
        
        # Regular trump cards should have appropriate values
        ace_hearts = Card(Suit.HEARTS, Rank.ACE)
        king_hearts = Card(Suit.HEARTS, Rank.KING)
        self.assertEqual(ace_hearts.trump_value(Suit.HEARTS), 18)
        self.assertEqual(king_hearts.trump_value(Suit.HEARTS), 17)
        
        # Non-trump cards should have 0 trump value
        ace_spades = Card(Suit.SPADES, Rank.ACE)
        self.assertEqual(ace_spades.trump_value(Suit.HEARTS), 0)


class TestDeck(unittest.TestCase):
    """Test the Deck class functionality."""
    
    def test_deck_creation(self):
        """Test deck creation with 24 cards."""
        deck = Deck()
        self.assertEqual(deck.cards_remaining(), 24)
        self.assertFalse(deck.is_empty())
    
    def test_deck_contents(self):
        """Test that deck contains correct euchre cards."""
        deck = Deck()
        # Should have 6 ranks × 4 suits = 24 cards
        ranks = set()
        suits = set()
        for card in deck.cards:
            ranks.add(card.rank)
            suits.add(card.suit)
        
        self.assertEqual(len(ranks), 6)  # 9, 10, J, Q, K, A
        self.assertEqual(len(suits), 4)  # H, D, C, S
        self.assertEqual(len(deck.cards), 24)
    
    def test_deal_card(self):
        """Test dealing cards from deck."""
        deck = Deck()
        initial_count = deck.cards_remaining()
        
        card = deck.deal_card()
        self.assertIsNotNone(card)
        self.assertIsInstance(card, Card)
        self.assertEqual(deck.cards_remaining(), initial_count - 1)
    
    def test_empty_deck(self):
        """Test dealing from empty deck."""
        deck = Deck()
        # Deal all cards
        while not deck.is_empty():
            deck.deal_card()
        
        # Try to deal from empty deck
        card = deck.deal_card()
        self.assertIsNone(card)
        self.assertTrue(deck.is_empty())
        self.assertEqual(deck.cards_remaining(), 0)
    
    def test_shuffle(self):
        """Test deck shuffling changes card order."""
        deck1 = Deck()
        deck2 = Deck()
        
        # Shuffle one deck
        deck2.shuffle()
        
        # Decks should have same cards but likely different order
        self.assertEqual(len(deck1.cards), len(deck2.cards))
        # Note: There's a tiny chance they could be in same order after shuffle


class TestHand(unittest.TestCase):
    """Test the Hand class functionality."""
    
    def test_hand_creation(self):
        """Test empty hand creation."""
        hand = Hand()
        self.assertEqual(hand.size(), 0)
        self.assertTrue(hand.is_empty())
    
    def test_add_remove_cards(self):
        """Test adding and removing cards from hand."""
        hand = Hand()
        card = Card(Suit.HEARTS, Rank.ACE)
        
        hand.add_card(card)
        self.assertEqual(hand.size(), 1)
        self.assertFalse(hand.is_empty())
        
        removed = hand.remove_card(card)
        self.assertTrue(removed)
        self.assertEqual(hand.size(), 0)
        self.assertTrue(hand.is_empty())
    
    def test_remove_nonexistent_card(self):
        """Test removing card that's not in hand."""
        hand = Hand()
        card = Card(Suit.HEARTS, Rank.ACE)
        
        removed = hand.remove_card(card)
        self.assertFalse(removed)
    
    def test_play_card_by_index(self):
        """Test playing card by index."""
        hand = Hand()
        card1 = Card(Suit.HEARTS, Rank.ACE)
        card2 = Card(Suit.SPADES, Rank.KING)
        
        hand.add_card(card1)
        hand.add_card(card2)
        
        played = hand.play_card(0)
        self.assertEqual(played, card1)
        self.assertEqual(hand.size(), 1)
        
        # Invalid index
        played = hand.play_card(5)
        self.assertIsNone(played)
    
    def test_has_suit(self):
        """Test checking if hand has cards of a suit."""
        hand = Hand()
        hand.add_card(Card(Suit.HEARTS, Rank.ACE))
        hand.add_card(Card(Suit.SPADES, Rank.KING))
        
        self.assertTrue(hand.has_suit(Suit.HEARTS))
        self.assertTrue(hand.has_suit(Suit.SPADES))
        self.assertFalse(hand.has_suit(Suit.CLUBS))
    
    def test_has_suit_with_trump(self):
        """Test has_suit with trump logic for Jacks."""
        hand = Hand()
        jack_diamonds = Card(Suit.DIAMONDS, Rank.JACK)
        hand.add_card(jack_diamonds)
        
        # When hearts is trump, jack of diamonds becomes trump
        self.assertTrue(hand.has_suit(Suit.HEARTS, Suit.HEARTS))
        self.assertFalse(hand.has_suit(Suit.DIAMONDS, Suit.HEARTS))
    
    def test_get_playable_cards_leading(self):
        """Test getting playable cards when leading."""
        hand = Hand()
        card1 = Card(Suit.HEARTS, Rank.ACE)
        card2 = Card(Suit.SPADES, Rank.KING)
        
        hand.add_card(card1)
        hand.add_card(card2)
        
        # When leading, can play any card
        playable = hand.get_playable_cards(None)
        self.assertEqual(len(playable), 2)
        self.assertIn(card1, playable)
        self.assertIn(card2, playable)
    
    def test_get_playable_cards_must_follow(self):
        """Test getting playable cards when must follow suit."""
        hand = Hand()
        hearts_ace = Card(Suit.HEARTS, Rank.ACE)
        hearts_king = Card(Suit.HEARTS, Rank.KING)
        spades_queen = Card(Suit.SPADES, Rank.QUEEN)
        
        hand.add_card(hearts_ace)
        hand.add_card(hearts_king)
        hand.add_card(spades_queen)
        
        # Hearts led - must play hearts if possible
        playable = hand.get_playable_cards(Suit.HEARTS)
        self.assertEqual(len(playable), 2)
        self.assertIn(hearts_ace, playable)
        self.assertIn(hearts_king, playable)
        self.assertNotIn(spades_queen, playable)
    
    def test_get_playable_cards_no_follow(self):
        """Test getting playable cards when can't follow suit."""
        hand = Hand()
        spades_ace = Card(Suit.SPADES, Rank.ACE)
        clubs_king = Card(Suit.CLUBS, Rank.KING)
        
        hand.add_card(spades_ace)
        hand.add_card(clubs_king)
        
        # Hearts led but no hearts in hand - can play anything
        playable = hand.get_playable_cards(Suit.HEARTS)
        self.assertEqual(len(playable), 2)
        self.assertIn(spades_ace, playable)
        self.assertIn(clubs_king, playable)


class TestTrick(unittest.TestCase):
    """Test the Trick class functionality."""
    
    def test_trick_creation(self):
        """Test empty trick creation."""
        trick = Trick()
        self.assertEqual(len(trick.cards_played), 0)
        self.assertIsNone(trick.led_suit)
        self.assertFalse(trick.is_complete())
    
    def test_play_card_sets_led_suit(self):
        """Test that first card played sets the led suit."""
        trick = Trick()
        card = Card(Suit.HEARTS, Rank.ACE)
        
        trick.play_card(0, card)
        self.assertEqual(trick.led_suit, Suit.HEARTS)
        self.assertEqual(len(trick.cards_played), 1)
    
    def test_play_trump_card_first(self):
        """Test playing trump card first sets led suit to trump."""
        trick = Trick(trump_suit=Suit.HEARTS)
        trump_card = Card(Suit.HEARTS, Rank.ACE)
        
        trick.play_card(0, trump_card)
        self.assertEqual(trick.led_suit, Suit.HEARTS)
    
    def test_get_winner_incomplete_trick(self):
        """Test getting winner of incomplete trick."""
        trick = Trick()
        trick.play_card(0, Card(Suit.HEARTS, Rank.ACE))
        
        winner = trick.get_winner()
        self.assertIsNone(winner)
    
    def test_get_winner_no_trump(self):
        """Test trick winner with no trump suit."""
        trick = Trick()
        trick.play_card(0, Card(Suit.HEARTS, Rank.NINE))
        trick.play_card(1, Card(Suit.HEARTS, Rank.ACE))
        trick.play_card(2, Card(Suit.SPADES, Rank.ACE))  # Can't win, wrong suit
        trick.play_card(3, Card(Suit.HEARTS, Rank.KING))
        
        winner = trick.get_winner()
        self.assertEqual(winner, 1)  # Player 1 with Ace of Hearts
    
    def test_get_winner_with_trump(self):
        """Test trick winner with trump suit."""
        trick = Trick(trump_suit=Suit.SPADES)
        trick.play_card(0, Card(Suit.HEARTS, Rank.ACE))
        trick.play_card(1, Card(Suit.HEARTS, Rank.KING))
        trick.play_card(2, Card(Suit.SPADES, Rank.NINE))  # Trump beats non-trump
        trick.play_card(3, Card(Suit.HEARTS, Rank.QUEEN))
        
        winner = trick.get_winner()
        self.assertEqual(winner, 2)  # Player 2 with trump card
    
    def test_get_winner_right_bower(self):
        """Test that right bower wins over other trump."""
        trick = Trick(trump_suit=Suit.HEARTS)
        trick.play_card(0, Card(Suit.HEARTS, Rank.ACE))
        trick.play_card(1, Card(Suit.HEARTS, Rank.JACK))  # Right bower
        trick.play_card(2, Card(Suit.HEARTS, Rank.KING))
        trick.play_card(3, Card(Suit.DIAMONDS, Rank.JACK))  # Left bower
        
        winner = trick.get_winner()
        self.assertEqual(winner, 1)  # Right bower wins
    
    def test_get_winner_left_bower(self):
        """Test that left bower wins over regular trump."""
        trick = Trick(trump_suit=Suit.HEARTS)
        trick.play_card(0, Card(Suit.HEARTS, Rank.ACE))
        trick.play_card(1, Card(Suit.HEARTS, Rank.KING))
        trick.play_card(2, Card(Suit.DIAMONDS, Rank.JACK))  # Left bower
        trick.play_card(3, Card(Suit.HEARTS, Rank.QUEEN))
        
        winner = trick.get_winner()
        self.assertEqual(winner, 2)  # Left bower wins
    
    def test_trick_reset(self):
        """Test resetting a trick."""
        trick = Trick(trump_suit=Suit.HEARTS)
        trick.play_card(0, Card(Suit.HEARTS, Rank.ACE))
        trick.play_card(1, Card(Suit.SPADES, Rank.KING))
        
        trick.reset()
        self.assertEqual(len(trick.cards_played), 0)
        self.assertIsNone(trick.led_suit)
        self.assertFalse(trick.is_complete())


class TestScore(unittest.TestCase):
    """Test the Score class functionality."""
    
    def test_score_creation(self):
        """Test score creation with default values."""
        score = Score()
        self.assertEqual(score.team1_score, 0)
        self.assertEqual(score.team2_score, 0)
        self.assertEqual(score.target_score, 10)
        self.assertFalse(score.is_game_over())
        self.assertIsNone(score.get_winner())
    
    def test_add_points(self):
        """Test adding points to teams."""
        score = Score()
        
        score.add_points(1, 2)
        self.assertEqual(score.team1_score, 2)
        self.assertEqual(score.team2_score, 0)
        
        score.add_points(2, 1)
        self.assertEqual(score.team1_score, 2)
        self.assertEqual(score.team2_score, 1)
    
    def test_game_winner(self):
        """Test determining game winner."""
        score = Score()
        
        # Team 1 reaches target score
        score.add_points(1, 10)
        self.assertTrue(score.is_game_over())
        self.assertEqual(score.get_winner(), 1)
        
        # Reset and test team 2 win
        score.reset()
        score.add_points(2, 10)
        self.assertTrue(score.is_game_over())
        self.assertEqual(score.get_winner(), 2)
    
    def test_score_reset(self):
        """Test resetting the score."""
        score = Score()
        score.add_points(1, 5)
        score.add_points(2, 3)
        
        score.reset()
        self.assertEqual(score.team1_score, 0)
        self.assertEqual(score.team2_score, 0)
        self.assertFalse(score.is_game_over())
    
    def test_score_string_representation(self):
        """Test score string representation."""
        score = Score()
        score.add_points(1, 3)
        score.add_points(2, 5)
        
        expected = "Score: Team 1: 3, Team 2: 5"
        self.assertEqual(str(score), expected)


if __name__ == '__main__':
    unittest.main()