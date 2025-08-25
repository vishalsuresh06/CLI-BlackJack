#!/usr/bin/env python3
"""
Main game logic for the Blackjack game
"""

import time
from typing import List
from models import Deck, Hand
from ui import UI
from db import update_balance

class BlackjackGame:
    def __init__(self):
        self.ui = UI()
        self.player_name = None
        self.player_money = None
        self.game_initialized = False
        self.current_username = None  # Store username for database updates
        self.ui.clear_screen()
        
        # Validate account and get player info
        if self.ui.validate_account():
            self.player_name = self.ui.player_name
            self.player_money = self.ui.player_money
            self.current_username = self.ui.current_username  # Get username from UI
            self.game_initialized = True
            self.ui.show_welcome(self.player_name, self.player_money)
            self.deck = Deck()
        else:
            # User chose to quit
            self.game_initialized = False
    
    def update_database_balance(self):
        """Update the user's balance in the database"""
        if self.current_username and self.player_money is not None:
            if update_balance(self.current_username, self.player_money):
                print(f"Balance updated in database: ${self.player_money}")
            else:
                print("Warning: Failed to update balance in database")
    
    def player_turn(self, player_hands: List[Hand], dealer_hand: Hand) -> List[Hand]:
        """Handle player's turn for all hands"""
        hand_index = 0
        
        while hand_index < len(player_hands):
            hand = player_hands[hand_index]
            
            while not hand.stood and not hand.is_bust() and not hand.is_blackjack():
                self.ui.display_hands(player_hands, dealer_hand, self.player_money, True, hand_index, self.deck)
                
                action = self.ui.get_player_action(hand, self.player_money, player_hands, dealer_hand, hand_index)
                
                if action == 'h':
                    hand.add_card(self.deck.draw())
                    if hand.is_bust():
                        self.ui.display_hands(player_hands, dealer_hand, self.player_money, True, hand_index, self.deck)
                        self.ui.show_bust_message()
                
                elif action == 's':
                    hand.stood = True
                
                elif action == 'd':
                    self.player_money -= hand.bet
                    hand.bet *= 2
                    hand.doubled = True
                    hand.add_card(self.deck.draw())
                    hand.stood = True
                    if hand.is_bust():
                        self.ui.display_hands(player_hands, dealer_hand, self.player_money, True, hand_index, self.deck)
                        self.ui.show_bust_message()
                
                elif action == 'p':
                    # Split the hand
                    new_hand = Hand()
                    new_hand.bet = hand.bet
                    self.player_money -= hand.bet
                    new_hand.add_card(hand.cards.pop())
                    hand.add_card(self.deck.draw())
                    new_hand.add_card(self.deck.draw())
                    player_hands.insert(hand_index + 1, new_hand)
                
                elif action == 'i':
                    insurance_bet = hand.bet // 2
                    if self.player_money >= insurance_bet:
                        self.player_money -= insurance_bet
                        if dealer_hand.is_blackjack():
                            self.player_money += insurance_bet * 3
                            self.ui.show_insurance_result(insurance_bet, True)
                        else:
                            self.ui.show_insurance_result(insurance_bet, False)
            
            hand_index += 1
        
        return player_hands
    
    def dealer_turn(self, dealer_hand: Hand):
        """Handle dealer's turn"""
        while dealer_hand.value() < 17:
            dealer_hand.add_card(self.deck.draw())
            self.ui.display_hands([], dealer_hand, self.player_money, False, deck=self.deck)
            time.sleep(1)
    
    def determine_winners(self, player_hands: List[Hand], dealer_hand: Hand):
        """Determine winners and handle payouts"""
        self.ui.show_results_header()
        
        for i, hand in enumerate(player_hands):
            self.player_money = self.ui.show_hand_result(
                hand, i, len(player_hands), dealer_hand, self.player_money
            )
    
    def play_round(self):
        """Play a single round of blackjack"""
        # Get bet
        bet = self.ui.get_bet(self.player_money)
        if bet == -1:
            return False
        
        self.player_money -= bet
        
        # Deal initial cards
        player_hand = Hand()
        player_hand.bet = bet
        dealer_hand = Hand()
        
        player_hand.add_card(self.deck.draw())
        dealer_hand.add_card(self.deck.draw())
        player_hand.add_card(self.deck.draw())
        dealer_hand.add_card(self.deck.draw())
        
        player_hands = [player_hand]
        
        # Check for dealer blackjack
        if dealer_hand.cards[0].rank == 'A':
            self.ui.display_hands(player_hands, dealer_hand, self.player_money, deck=self.deck)
            self.ui.check_dealer_blackjack()
        
        # Player's turn
        if not dealer_hand.is_blackjack():
            player_hands = self.player_turn(player_hands, dealer_hand)
        
        # Dealer's turn (if any player hand is still active)
        active_hands = [h for h in player_hands if not h.is_bust()]
        if active_hands and not dealer_hand.is_blackjack():
            self.ui.display_hands(player_hands, dealer_hand, self.player_money, False, deck=self.deck)
            self.ui.show_dealer_turn()
            self.dealer_turn(dealer_hand)
        
        # Show final hands and determine winners
        self.ui.display_hands(player_hands, dealer_hand, self.player_money, False, deck=self.deck)
        self.determine_winners(player_hands, dealer_hand)
        
        self.ui.show_final_bankroll(self.player_money)
        
        # Update balance in database after each round
        self.update_database_balance()
        
        if self.player_money < self.ui.minimum_bet:
            self.ui.show_game_over_message()
            return False
        
        return self.ui.ask_play_again()
    
    def run(self):
        """Main game loop"""
        if not self.game_initialized:
            print("Game not initialized. Exiting.")
            return
        
        playing = True
        
        while playing and self.player_money >= self.ui.minimum_bet:
            playing = self.play_round()
        
        # Final balance update when game ends
        self.update_database_balance()
        self.ui.show_final_message(self.player_money)

if __name__ == "__main__":
    game = BlackjackGame()
    game.run() 