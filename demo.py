#!/usr/bin/env python3
"""
Simple demonstration of the euchre classes working together.
"""

from euchre import Card, Deck, Hand, Trick, Score, Suit, Rank


def main():
    """Demonstrate basic euchre functionality."""
    print("=== Euchre Card Game Demo ===\n")
    
    # Create and shuffle a deck
    deck = Deck()
    deck.shuffle()
    print(f"Created deck with {deck.cards_remaining()} cards")
    
    # Deal hands to 4 players
    hands = [Hand() for _ in range(4)]
    for _ in range(5):  # 5 cards per player
        for hand in hands:
            card = deck.deal_card()
            if card:
                hand.add_card(card)
    
    print(f"Dealt 5 cards to each of 4 players")
    print(f"Cards remaining in deck: {deck.cards_remaining()}")
    
    # Show each player's hand
    for i, hand in enumerate(hands):
        print(f"Player {i}: {hand}")
    
    # Simulate a trick with hearts as trump
    trump_suit = Suit.HEARTS
    trick = Trick(trump_suit=trump_suit)
    print(f"\n=== Playing a Trick (Trump: {trump_suit.value}) ===")
    
    # Each player plays their first card
    for i, hand in enumerate(hands):
        if hand.size() > 0:
            card = hand.play_card(0)  # Play first card
            trick.play_card(i, card)
            print(f"Player {i} plays: {card}")
    
    # Determine winner
    if trick.is_complete():
        winner = trick.get_winner()
        print(f"Trick winner: Player {winner}")
    
    # Demonstrate scoring
    score = Score()
    print(f"\n=== Scoring Demo ===")
    print(f"Initial score: {score}")
    
    score.add_points(1, 2)
    print(f"Team 1 scores 2 points: {score}")
    
    score.add_points(2, 1)
    print(f"Team 2 scores 1 point: {score}")
    
    # Demonstrate card trump logic
    print(f"\n=== Trump Card Examples ===")
    right_bower = Card(Suit.HEARTS, Rank.JACK)
    left_bower = Card(Suit.DIAMONDS, Rank.JACK)
    trump_ace = Card(Suit.HEARTS, Rank.ACE)
    non_trump = Card(Suit.SPADES, Rank.ACE)
    
    print(f"Right bower ({right_bower}) trump value: {right_bower.trump_value(trump_suit)}")
    print(f"Left bower ({left_bower}) trump value: {left_bower.trump_value(trump_suit)}")
    print(f"Trump ace ({trump_ace}) trump value: {trump_ace.trump_value(trump_suit)}")
    print(f"Non-trump ace ({non_trump}) trump value: {non_trump.trump_value(trump_suit)}")
    
    print(f"\nDemo complete! All classes working correctly.")


if __name__ == "__main__":
    main()