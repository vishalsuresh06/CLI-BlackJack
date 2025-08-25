#!/usr/bin/env python3
"""
User interface and display functions for the Blackjack game
"""

import os
import time
from typing import List
from models import Hand
from db import create_user, validate_account, get_user_data, check_user_exists

class UI:
    def __init__(self):
        self.minimum_bet = 10
        self.player_name = "Player"
        self.player_money = 2000  # Starting bankroll
        self.current_username = None  # Store current username for database updates
    
    def clear_screen(self):
        """Clear the terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')       

    def validate_account(self):
        """Simple welcome screen with menu options"""
        self.clear_screen()
        print("=" * 50)
        print(" " * 15 + "♠♥ BLACKJACK ♦♣")
        print("=" * 50)
        print("\nWelcome to Terminal Blackjack!")
        print("=" * 50)
        
        while True:
            print("\nOptions:")
            print("1. Sign In")
            print("2. Sign Up")
            print("3. Quit")
            
            choice = input("\nEnter your choice (1-3): ").strip()
            
            if choice == "1":
                # Sign in
                return self.sign_in()
            elif choice == "2":
                # Sign up
                return self.sign_up()
            elif choice == "3":
                print("Goodbye!")
                return False
            else:
                print("Invalid choice! Please enter 1, 2, or 3.")

    def sign_in(self):
        """Sign in function"""
        print("\n=== SIGN IN ===")
        username = input("Enter username: ").strip()
        if not username:
            print("Username cannot be empty!")
            return False
        
        password = input("Enter password: ").strip()
        if not password:
            print("Password cannot be empty!")
            return False
        
        if validate_account(username, password):
            # Get user data and set player info
            self.player_name, self.player_money = get_user_data(username)
            self.current_username = username  # Store username for database updates
            return True
        else:
            return False

    def sign_up(self):
        """Sign up function"""
        print("\n=== SIGN UP ===")
        username = input("Enter username: ").strip()
        if not username:
            print("Username cannot be empty!")
            return False
        
        if check_user_exists(username):
            print("Username already exists!")
            return False
        
        name = input("Enter your full name: ").strip()
        if not name:
            print("Name cannot be empty!")
            return False
        
        password = input("Enter password: ").strip()
        if not password:
            print("Password cannot be empty!")
            return False
        
        confirm_password = input("Confirm password: ").strip()
        if password != confirm_password:
            print("Passwords do not match!")
            return False
        
        if create_user(username, password, name):
            # Set player info for newly created user
            self.player_name, self.player_money = get_user_data(username)
            self.current_username = username  # Store username for database updates
            return True
        else:
            return False

    def show_welcome(self, player_name: str, player_balance: int):
        """Display welcome message"""
        print("=" * 50)
        print(" " * 15 + "♠♥ BLACKJACK ♦♣")
        print("=" * 50)
        print(f"\nWelcome to Terminal Blackjack!")
        print(f"Starting bankroll: ${player_balance}")
        print(f"Minimum bet: ${self.minimum_bet}")
        print("\nRules:")
        print("• Blackjack pays 3:2")
        print("• Dealer stands on 17")
        print("• Double down on any two cards")
        print("• Split pairs allowed")
        print("• Insurance pays 2:1")
        print("\nPress Enter to start...")
        input()
    
    def display_hands(self, player_hands: List[Hand], dealer_hand: Hand, 
                     player_money: int, hide_dealer: bool = True, current_hand: int = 0, deck=None):
        """Display all hands with ASCII cards"""
        self.clear_screen()
        print("=" * 50)
        print(" " * 15 + "♠♥ BLACKJACK ♦♣")
        print("=" * 50)
        print(f"Bankroll: ${player_money}")
        if deck:
            current_cards = deck.cards_remaining()
            total_cards = deck.total_cards_remaining()
            print(f"Current deck: {current_cards} cards | Total remaining: {total_cards} cards")
        print()
        
        # Dealer's hand
        print("DEALER'S HAND:")
        if hide_dealer and len(dealer_hand.cards) > 1:
            dealer_hand.cards[1].hidden = True
            dealer_value = "?"
        else:
            dealer_hand.cards[1].hidden = False
            dealer_value = dealer_hand.value()
        
        # Display dealer cards horizontally
        dealer_cards_art = [card.ascii_art() for card in dealer_hand.cards]
        for line_num in range(7):
            line = ""
            for card_art in dealer_cards_art:
                line += card_art[line_num] + " "
            print(line)
        
        if not hide_dealer:
            print(f"Value: {dealer_value}")
            if dealer_hand.is_blackjack():
                print("BLACKJACK!")
            elif dealer_hand.is_bust():
                print("BUST!")
        print()
        
        # Player's hands
        for i, hand in enumerate(player_hands):
            if len(player_hands) > 1:
                prefix = "→ " if i == current_hand else "  "
                print(f"{prefix}HAND {i+1} (Bet: ${hand.bet}):")
            else:
                print(f"YOUR HAND (Bet: ${hand.bet}):")
            
            # Display player cards horizontally
            player_cards_art = [card.ascii_art() for card in hand.cards]
            for line_num in range(7):
                line = ""
                for card_art in player_cards_art:
                    line += card_art[line_num] + " "
                if len(player_hands) > 1 and i == current_hand:
                    print("  " + line)
                else:
                    print(line)
            
            print(f"Value: {hand.value()}")
            if hand.is_blackjack():
                print("BLACKJACK!")
            elif hand.is_bust():
                print("BUST!")
            elif hand.stood:
                print("STOOD")
            print()
    
    def get_bet(self, player_money: int) -> int:
        """Get bet amount from player"""
        while True:
            try:
                print(f"\nBankroll: ${player_money}")
                bet = input(f"Enter bet amount (min ${self.minimum_bet}, 'q' to quit): ")
                if bet.lower() == 'q':
                    return -1
                bet = int(bet)
                if bet < self.minimum_bet:
                    print(f"Minimum bet is ${self.minimum_bet}")
                elif bet > player_money:
                    print(f"You only have ${player_money}")
                else:
                    return bet
            except ValueError:
                print("Please enter a valid number")
    
    def get_player_action(self, hand: Hand, player_money: int, player_hands: List[Hand], 
                         dealer_hand: Hand, hand_index: int) -> str:
        """Get player action for current hand"""
        # Build available actions
        actions = ['h', 's']
        action_text = "(H)it, (S)tand"
        
        if len(hand.cards) == 2 and player_money >= hand.bet:
            if not hand.doubled:
                actions.append('d')
                action_text += ", (D)ouble"
            
            if hand.can_split() and len(player_hands) < 4:
                actions.append('p')
                action_text += ", s(P)lit"
        
        # Check for insurance option
        if (len(hand.cards) == 2 and dealer_hand.cards[0].rank == 'A' 
            and hand_index == 0 and len(player_hands) == 1):
            actions.append('i')
            action_text += ", (I)nsurance"
        
        return input(f"\n{action_text}: ").lower()
    
    def show_bust_message(self):
        """Show bust message and wait"""
        print("BUST! You lose this hand.")
        time.sleep(2)
    
    def show_insurance_result(self, insurance_bet: int, dealer_blackjack: bool):
        """Show insurance result"""
        if dealer_blackjack:
            print(f"Insurance pays! You win ${insurance_bet * 2}")
        else:
            print(f"Insurance lost. -${insurance_bet}")
        time.sleep(2)
    
    def show_dealer_turn(self):
        """Show dealer turn message"""
        print("\nDealer's turn...")
        time.sleep(1)
    
    def show_results_header(self):
        """Show results section header"""
        print("\n" + "=" * 50)
        print("RESULTS:")
        print("=" * 50)
    
    def show_hand_result(self, hand: Hand, hand_index: int, total_hands: int, 
                        dealer_hand: Hand, player_money: int) -> int:
        """Show result for a single hand and return updated player money"""
        if total_hands > 1:
            print(f"\nHand {hand_index+1}:")
        
        if hand.is_bust():
            print(f"  Bust! You lose ${hand.bet}")
            return player_money
        elif dealer_hand.is_bust():
            winnings = hand.bet * 2
            if hand.is_blackjack():
                winnings = int(hand.bet * 2.5)
            player_money += winnings
            print(f"  Dealer bust! You win ${winnings - hand.bet}")
        elif hand.is_blackjack() and not dealer_hand.is_blackjack():
            winnings = int(hand.bet * 2.5)
            player_money += winnings
            print(f"  Blackjack! You win ${winnings - hand.bet}")
        elif dealer_hand.is_blackjack() and not hand.is_blackjack():
            print(f"  Dealer blackjack! You lose ${hand.bet}")
        elif hand.value() > dealer_hand.value():
            player_money += hand.bet * 2
            print(f"  You win ${hand.bet}!")
        elif hand.value() < dealer_hand.value():
            print(f"  You lose ${hand.bet}")
        else:
            player_money += hand.bet
            print("  Push! Bet returned")
        
        return player_money
    
    def show_final_bankroll(self, player_money: int):
        """Show final bankroll"""
        print(f"\nBankroll: ${player_money}")
    
    def show_game_over_message(self):
        """Show game over message"""
        print("\nYou're out of money! Game over.")
    
    def ask_play_again(self) -> bool:
        """Ask if player wants to play another round"""
        again = input("\nPlay another round? (y/n): ").lower()
        return again == 'y'
    
    def show_final_message(self, player_money: int):
        """Show final game message"""
        print("\n" + "=" * 50)
        print(f"Final bankroll: ${player_money}")
        print("Thanks for playing Terminal Blackjack!")
        print("=" * 50)
    
    def check_dealer_blackjack(self) -> bool:
        """Check if dealer has blackjack when showing Ace"""
        check = input("\nDealer shows Ace. Check for blackjack? (Enter): ")
        return True  # This is just a placeholder for the input
