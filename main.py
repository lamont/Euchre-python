"""
Euchre Game Simulation with Different Player Strategies
"""

import random
from abc import ABC, abstractmethod
from typing import List, Optional, Dict
from collections import defaultdict

from euchre import Card, Deck, Hand, Trick, Score, Suit, Rank


class Player(ABC):
    """Base class for all euchre players."""
    
    def __init__(self, name: str, player_id: int):
        self.name = name
        self.player_id = player_id
        self.hand = Hand()
    
    @abstractmethod
    def choose_card(self, trick: Trick, playable_cards: List[Card]) -> Card:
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


class RandomPlayer(Player):
    """Player that makes random legal moves."""
    
    def choose_card(self, trick: Trick, playable_cards: List[Card]) -> Card:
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


class HighCardPlayer(Player):
    """Player that always plays the highest card available."""
    
    def choose_card(self, trick: Trick, playable_cards: List[Card]) -> Card:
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


class MinWinPlayer(Player):
    """Player that attempts to take tricks with minimum possible card."""
    
    def choose_card(self, trick: Trick, playable_cards: List[Card]) -> Card:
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
    
    def _get_current_winning_card(self, trick: Trick) -> Optional[Card]:
        """Get the card currently winning the trick."""
        if not trick.cards_played:
            return None
        
        winning_card = trick.cards_played[0][1]
        for _, card in trick.cards_played[1:]:
            if trick._card_beats(card, winning_card):
                winning_card = card
        return winning_card
    
    def _can_beat_card(self, my_card: Card, their_card: Card, trick: Trick) -> bool:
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


class EuchreGame:
    """Manages a complete euchre game between 4 players."""
    
    def __init__(self, players: List[Player]):
        if len(players) != 4:
            raise ValueError("Euchre requires exactly 4 players")
        
        self.players = players
        self.deck = Deck()
        self.score = Score()
        self.trump_suit = None
        self.dealer = 0
        
    def play_game(self) -> int:
        """Play a complete game of euchre. Returns winning team (1 or 2)."""
        while not self.score.is_game_over():
            self._play_hand()
            self.dealer = (self.dealer + 1) % 4
        
        return self.score.get_winner()
    
    def _play_hand(self):
        """Play one hand of euchre (5 tricks)."""
        # Deal cards
        self.deck = Deck()
        self.deck.shuffle()
        
        for player in self.players:
            player.hand = Hand()
            for _ in range(5):
                card = self.deck.deal_card()
                if card:
                    player.hand.add_card(card)
        
        # Simple trump selection - use a random suit for now
        self.trump_suit = random.choice(list(Suit))
        
        # Play 5 tricks
        tricks_won = [0, 0]  # team1, team2
        leader = (self.dealer + 1) % 4
        
        for _ in range(5):
            leader = self._play_trick(leader)
            # Team 1: players 0,2; Team 2: players 1,3
            team = 1 if leader in [0, 2] else 2
            tricks_won[team - 1] += 1
        
        # Score the hand
        if tricks_won[0] > tricks_won[1]:
            self.score.add_points(1, 1)
        else:
            self.score.add_points(2, 1)
    
    def _play_trick(self, leader: int) -> int:
        """Play one trick. Returns the player who won."""
        trick = Trick(trump_suit=self.trump_suit)
        
        for i in range(4):
            player_idx = (leader + i) % 4
            player = self.players[player_idx]
            
            # Get playable cards
            playable_cards = player.hand.get_playable_cards(trick.led_suit, self.trump_suit)
            
            # Player chooses card
            chosen_card = player.choose_card(trick, playable_cards)
            
            # Play the card
            player.hand.remove_card(chosen_card)
            trick.play_card(player_idx, chosen_card)
        
        winner = trick.get_winner()
        return winner
    
    def play_detailed_game(self) -> int:
        """Play a complete game with detailed output."""
        hand_num = 1
        
        while not self.score.is_game_over():
            print(f"HAND {hand_num}")
            print("-" * 30)
            
            self._play_detailed_hand()
            print(f"Score after hand {hand_num}: {self.score}")
            print()
            
            self.dealer = (self.dealer + 1) % 4
            hand_num += 1
        
        winner = self.score.get_winner()
        print(f"GAME OVER! Team {winner} wins!")
        return winner
    
    def _play_detailed_hand(self):
        """Play one hand with detailed output."""
        # Show dealer
        dealer_name = self.players[self.dealer].name
        print(f"Dealer: {dealer_name} (Player {self.dealer})")
        
        # Deal cards
        self.deck = Deck()
        self.deck.shuffle()
        
        for player in self.players:
            player.hand = Hand()
            for _ in range(5):
                card = self.deck.deal_card()
                if card:
                    player.hand.add_card(card)
        
        # Deal one card face up for trump consideration
        trump_candidate = self.deck.deal_card()
        
        # Show initial hands
        print("\nInitial hands:")
        for i, player in enumerate(self.players):
            cards_str = ", ".join(str(card) for card in player.hand.cards)
            dealer_mark = " (DEALER)" if i == self.dealer else ""
            print(f"  {player.name}: [{cards_str}]{dealer_mark}")
        
        print(f"\nCard turned up for trump: {trump_candidate}")
        
        # Trump bidding phase
        self.trump_suit = self._conduct_trump_bidding(trump_candidate)
        print(f"Final trump suit: {self.trump_suit.name}")
        print()
        
        # Play 5 tricks
        tricks_won = [0, 0]  # team1, team2
        leader = (self.dealer + 1) % 4
        
        for trick_num in range(1, 6):
            print(f"Trick {trick_num}:")
            leader = self._play_detailed_trick(leader, trick_num)
            
            # Team 1: players 0,2; Team 2: players 1,3
            team = 1 if leader in [0, 2] else 2
            tricks_won[team - 1] += 1
            
            print(f"  Winner: {self.players[leader].name} (Team {team})")
            print(f"  Tricks won so far - Team 1: {tricks_won[0]}, Team 2: {tricks_won[1]}")
            print()
        
        # Score the hand
        if tricks_won[0] > tricks_won[1]:
            self.score.add_points(1, 1)
            print("Team 1 wins the hand!")
        else:
            self.score.add_points(2, 1)
            print("Team 2 wins the hand!")
    
    def _play_detailed_trick(self, leader: int, trick_num: int) -> int:
        """Play one trick with detailed output."""
        trick = Trick(trump_suit=self.trump_suit)
        
        for i in range(4):
            player_idx = (leader + i) % 4
            player = self.players[player_idx]
            
            # Show current hand
            cards_str = ", ".join(str(card) for card in player.hand.cards)
            print(f"  {player.name}'s hand: [{cards_str}]")
            
            # Get playable cards
            playable_cards = player.hand.get_playable_cards(trick.led_suit, self.trump_suit)
            if len(playable_cards) < len(player.hand.cards):
                playable_str = ", ".join(str(card) for card in playable_cards)
                print(f"    Must follow suit - playable: [{playable_str}]")
            
            # Player chooses card
            chosen_card = player.choose_card(trick, playable_cards)
            
            # Show the play
            strategy = type(player).__name__.replace("Player", "")
            print(f"    {player.name} ({strategy}) plays: {chosen_card}")
            
            # Play the card
            player.hand.remove_card(chosen_card)
            trick.play_card(player_idx, chosen_card)
        
        # Show trick summary
        print(f"  Trick cards: {[f'{self.players[pid].name}:{card}' for pid, card in trick.cards_played]}")
        
        winner = trick.get_winner()
        return winner
    
    def _conduct_trump_bidding(self, turned_card: Card) -> Suit:
        """Conduct the trump bidding phase and return the chosen trump suit."""
        print("\nTRUMP BIDDING PHASE:")
        print("Round 1 - Players decide whether to order the dealer to pick up the turned card")
        
        # First round: players can order the dealer to pick up the turned card
        starting_player = (self.dealer + 1) % 4
        dealer = self.players[self.dealer]
        
        for i in range(3):  # Only first 3 players get to bid (dealer doesn't bid on their own deal)
            player_idx = (starting_player + i) % 4
            player = self.players[player_idx]
            
            decision = player.should_order_trump(turned_card, player_idx, self.dealer)
            action = "ORDERS" if decision else "passes"
            print(f"  {player.name}: {action}")
            
            if decision:
                print(f"  → {player.name} orders {dealer.name} to pick up {turned_card}")
                
                # Dealer picks up the card and discards
                dealer.hand.add_card(turned_card)
                discard = dealer.discard_card(turned_card.suit)
                dealer.hand.remove_card(discard)
                
                print(f"  → {dealer.name} picks up {turned_card} and discards {discard} (face down)")
                print(f"  → Trump suit is: {turned_card.suit.name}")
                return turned_card.suit
        
        # Dealer's turn to pick up or pass
        dealer_decision = dealer.should_order_trump(turned_card, self.dealer, self.dealer)
        action = "picks up" if dealer_decision else "passes"
        print(f"  {dealer.name} (dealer): {action}")
        
        if dealer_decision:
            # Dealer picks up the card and discards
            dealer.hand.add_card(turned_card)
            discard = dealer.discard_card(turned_card.suit)
            dealer.hand.remove_card(discard)
            
            print(f"  → {dealer.name} picks up {turned_card} and discards {discard} (face down)")
            print(f"  → Trump suit is: {turned_card.suit.name}")
            return turned_card.suit
        
        print(f"  → All players passed. {turned_card} is turned down.")
        
        # Second round: players can name any suit except the turned card's suit
        print("\nRound 2 - Players can name any suit (except {})".format(turned_card.suit.name))
        
        for i in range(4):  # All players get a chance, starting with player left of dealer
            player_idx = (starting_player + i) % 4
            player = self.players[player_idx]
            
            trump_choice = player.choose_trump_suit(player_idx, self.dealer, turned_card)
            
            if trump_choice and trump_choice != turned_card.suit:
                print(f"  {player.name}: calls {trump_choice.name}")
                print(f"  → Trump suit is: {trump_choice.name}")
                return trump_choice
            else:
                print(f"  {player.name}: passes")
        
        # If no one names trump, dealer is forced to call something - "screw the dealer"
        print(f"  → All players passed. {dealer.name} (dealer) is screwed!")
        
        # Dealer forced to choose - pick a random suit that's not the turned card
        available_suits = [suit for suit in Suit if suit != turned_card.suit]
        forced_trump = random.choice(available_suits)
        print(f"  → {dealer.name} calls {forced_trump.name} (forced - screw the dealer!)")
        return forced_trump


def run_simulation(num_games: int = 10) -> Dict[str, Dict[str, int]]:
    """Run simulation with different player types."""
    
    # Player names for each strategy
    player_names = {
        'Random': ['Alice', 'Bob', 'Charlie', 'David'],
        'HighCard': ['Emma', 'Frank', 'Grace', 'Henry'], 
        'MinWin': ['Ivy', 'Jack', 'Kate', 'Leo']
    }
    
    # Statistics tracking
    stats = defaultdict(lambda: {'wins': 0, 'losses': 0})
    
    for game_num in range(num_games):
        # Create players for this game
        strategies = ['Random', 'HighCard', 'MinWin', 'Random']  # Mix strategies
        random.shuffle(strategies)  # Randomize strategy assignment
        
        players = []
        for i, strategy in enumerate(strategies):
            name = random.choice(player_names[strategy])
            if strategy == 'Random':
                players.append(RandomPlayer(name, i))
            elif strategy == 'HighCard':
                players.append(HighCardPlayer(name, i))
            elif strategy == 'MinWin':
                players.append(MinWinPlayer(name, i))
        
        # Play the game
        game = EuchreGame(players)
        winning_team = game.play_game()
        
        # Record results
        for i, player in enumerate(players):
            player_team = 1 if i in [0, 2] else 2
            strategy_type = type(player).__name__.replace('Player', '')
            
            if player_team == winning_team:
                stats[strategy_type]['wins'] += 1
            else:
                stats[strategy_type]['losses'] += 1
        
        print(f"Game {game_num + 1}: Team {winning_team} wins")
        print(f"  Players: {[f'{p.name}({type(p).__name__})' for p in players]}")
    
    return dict(stats)


def play_detailed_game():
    """Play a single game with detailed output."""
    print("Detailed Euchre Game")
    print("=" * 50)
    
    # Create players
    players = [
        RandomPlayer("Alice", 0),
        HighCardPlayer("Bob", 1), 
        MinWinPlayer("Carol", 2),
        RandomPlayer("Dave", 3)
    ]
    
    print("Players:")
    print("  Team 1: Alice (Random) & Carol (MinWin)")
    print("  Team 2: Bob (HighCard) & Dave (Random)")
    print()
    
    game = EuchreGame(players)
    game.play_detailed_game()


def main():
    print("Choose mode:")
    print("1. Single detailed game")
    print("2. 10-game simulation")
    
    choice = input("Enter choice (1 or 2): ").strip()
    
    if choice == "1":
        play_detailed_game()
    else:
        print("Euchre Strategy Simulation")
        print("=" * 40)
        
        results = run_simulation(10)
        
        print("\nFinal Results:")
        print("-" * 40)
        for strategy, record in results.items():
            total_games = record['wins'] + record['losses']
            win_rate = record['wins'] / total_games * 100 if total_games > 0 else 0
            print(f"{strategy:10} | Wins: {record['wins']:2} | Losses: {record['losses']:2} | Win Rate: {win_rate:5.1f}%")


if __name__ == "__main__":
    main()
