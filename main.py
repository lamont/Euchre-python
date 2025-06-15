"""
Euchre Game Simulation with Different Player Strategies
"""

import random
from typing import Dict, List
from collections import defaultdict

from euchre import Card, Deck, Hand, Trick, Score, Suit
from player_base import Player
from players import RandomPlayer, HighCardPlayer, MinWinPlayer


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
        self.trump_maker = None  # Track who made trump for euchre scoring
        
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
        
        # Score the hand with proper euchre rules
        self._score_hand(tricks_won)
    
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
        
        # Score the hand with proper euchre rules
        self._score_hand(tricks_won)
        print("Team 1 wins the hand!" if tricks_won[0] > tricks_won[1] else "Team 2 wins the hand!")
    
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
    
    def _score_hand(self, tricks_won: List[int]):
        """Score a hand according to euchre rules."""
        team1_tricks, team2_tricks = tricks_won[0], tricks_won[1]
        
        # Determine trump maker's team
        trump_maker_team = 1 if self.trump_maker in [0, 2] else 2
        defending_team = 2 if trump_maker_team == 1 else 1
        
        if trump_maker_team == 1:
            if team1_tricks >= 3:
                # Trump makers won
                if team1_tricks == 5:
                    # March - 2 points
                    self.score.add_points(1, 2)
                    print(f"  → Team 1 marched! (5-0) - 2 points")
                else:
                    # Normal win - 1 point
                    self.score.add_points(1, 1)
                    print(f"  → Team 1 wins ({team1_tricks}-{team2_tricks}) - 1 point")
            else:
                # Trump makers were euchred
                self.score.add_points(2, 2)
                print(f"  → Team 1 euchred! ({team1_tricks}-{team2_tricks}) - Team 2 gets 2 points")
        else:  # trump_maker_team == 2
            if team2_tricks >= 3:
                # Trump makers won
                if team2_tricks == 5:
                    # March - 2 points
                    self.score.add_points(2, 2)
                    print(f"  → Team 2 marched! (5-0) - 2 points")
                else:
                    # Normal win - 1 point
                    self.score.add_points(2, 1)
                    print(f"  → Team 2 wins ({team2_tricks}-{team1_tricks}) - 1 point")
            else:
                # Trump makers were euchred
                self.score.add_points(1, 2)
                print(f"  → Team 2 euchred! ({team2_tricks}-{team1_tricks}) - Team 1 gets 2 points")
    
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
                
                # Track trump maker for scoring
                self.trump_maker = player_idx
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
            
            # Track trump maker for scoring
            self.trump_maker = self.dealer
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
                
                # Track trump maker for scoring
                self.trump_maker = player_idx
                return trump_choice
            else:
                print(f"  {player.name}: passes")
        
        # If no one names trump, dealer is forced to call something - "screw the dealer"
        print(f"  → All players passed. {dealer.name} (dealer) is screwed!")
        
        # Dealer forced to choose - pick a random suit that's not the turned card
        available_suits = [suit for suit in Suit if suit != turned_card.suit]
        forced_trump = random.choice(available_suits)
        print(f"  → {dealer.name} calls {forced_trump.name} (forced - screw the dealer!)")
        
        # Track trump maker for scoring
        self.trump_maker = self.dealer
        return forced_trump


def run_simulation(num_games: int = 100) -> Dict[str, Dict[str, int]]:
    """Run simulation with different player types and randomized teams."""
    
    # Player names for each strategy
    player_names = {
        'Random': ['Alice', 'Bob', 'Charlie', 'David', 'Eve', 'Frank'],
        'HighCard': ['Grace', 'Henry', 'Ivy', 'Jack', 'Kate', 'Leo'], 
        'MinWin': ['Maya', 'Nick', 'Olivia', 'Paul', 'Quinn', 'Ruby']
    }
    
    # Statistics tracking
    stats = defaultdict(lambda: {'wins': 0, 'losses': 0})
    
    for game_num in range(num_games):
        # Create players with completely randomized strategies and teams
        all_strategies = ['Random', 'HighCard', 'MinWin', 'Random']  # 4 players total
        random.shuffle(all_strategies)  # Randomize strategy assignment
        
        players = []
        for i, strategy in enumerate(all_strategies):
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
        
        # Record results - teams are now randomized by strategy placement
        for i, player in enumerate(players):
            player_team = 1 if i in [0, 2] else 2
            strategy_type = type(player).__name__.replace('Player', '')
            
            if player_team == winning_team:
                stats[strategy_type]['wins'] += 1
            else:
                stats[strategy_type]['losses'] += 1
        
        # Show team composition for this game
        team1_players = [f'{players[0].name}({type(players[0]).__name__})', 
                        f'{players[2].name}({type(players[2]).__name__})']
        team2_players = [f'{players[1].name}({type(players[1]).__name__})', 
                        f'{players[3].name}({type(players[3]).__name__})']
        
        print(f"Game {game_num + 1}: Team {winning_team} wins")
        print(f"  Team 1: {team1_players}")
        print(f"  Team 2: {team2_players}")
    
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
    print("2. 100-game simulation")
    
    choice = input("Enter choice (1 or 2): ").strip()
    
    if choice == "1":
        play_detailed_game()
    else:
        print("Euchre Strategy Simulation")
        print("=" * 40)
        
        results = run_simulation(100)
        
        print("\nFinal Results:")
        print("-" * 40)
        for strategy, record in results.items():
            total_games = record['wins'] + record['losses']
            win_rate = record['wins'] / total_games * 100 if total_games > 0 else 0
            print(f"{strategy:10} | Wins: {record['wins']:2} | Losses: {record['losses']:2} | Win Rate: {win_rate:5.1f}%")


if __name__ == "__main__":
    main()
