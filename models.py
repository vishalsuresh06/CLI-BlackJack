#!/usr/bin/env python3
"""
Data models for the Blackjack game
"""

import random
from typing import List
from enum import Enum

class Suit(Enum):
    HEARTS = '♥'
    DIAMONDS = '♦'
    CLUBS = '♣'
    SPADES = '♠'

class Card:
    def __init__(self, rank: str, suit: Suit):
        self.rank = rank
        self.suit = suit
        self.hidden = False
    
    def value(self) -> List[int]:
        """Return possible values for the card"""
        if self.rank in ['J', 'Q', 'K']:
            return [10]
        elif self.rank == 'A':
            return [1, 11]
        else:
            return [int(self.rank)]
    
    def __str__(self):
        if self.hidden:
            return "??"
        return f"{self.rank}{self.suit.value}"
    
    def ascii_art(self) -> List[str]:
        """Return ASCII art representation of the card"""
        if self.hidden:
            return [
                "┌─────────┐",
                "│░░░░░░░░░│",
                "│░░░░░░░░░│",
                "│░░░░░░░░░│",
                "│░░░░░░░░░│",
                "│░░░░░░░░░│",
                "└─────────┘"
            ]
        
        # Adjust spacing for 10
        rank_display = self.rank if self.rank != '10' else '10'
        suit_display = self.suit.value
        
        if self.rank == '10':
            return [
                "┌─────────┐",
                f"│{rank_display}       │",
                f"│         │",
                f"│    {suit_display}    │",
                f"│         │",
                f"│       {rank_display}│",
                "└─────────┘"
            ]
        else:
            return [
                "┌─────────┐",
                f"│{rank_display}        │",
                f"│         │",
                f"│    {suit_display}    │",
                f"│         │",
                f"│        {rank_display}│",
                "└─────────┘"
            ]

class Deck:
    def __init__(self, num_decks: int = 1):
        self.num_decks = num_decks
        self.current_deck = []
        self.backup_deck = []
        self.initialize_decks()
    
    def initialize_decks(self):
        """Initialize both decks"""
        self.current_deck = self.create_deck()
        self.backup_deck = self.create_deck()
        print(f"Two decks initialized! Current deck: {len(self.current_deck)} cards, Backup deck: {len(self.backup_deck)} cards")
    
    def create_deck(self):
        """Create a single deck of cards"""
        cards = []
        ranks = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
        for _ in range(self.num_decks):
            for suit in Suit:
                for rank in ranks:
                    cards.append(Card(rank, suit))
        random.shuffle(cards)
        return cards
    
    def shuffle(self):
        """Shuffle the backup deck and make it the current deck"""
        if self.backup_deck:
            self.current_deck = self.backup_deck.copy()
            self.backup_deck = self.create_deck()
            print(f"Deck switched! Current deck: {len(self.current_deck)} cards, Backup deck: {len(self.backup_deck)} cards")
        else:
            # If no backup deck, create both decks
            self.initialize_decks()
    
    def draw(self) -> Card:
        """Draw a card from the current deck"""
        # If current deck is empty, switch to backup deck
        if len(self.current_deck) == 0:
            print(f"Current deck empty! Switching to backup deck...")
            self.shuffle()
        
        # Safety check - if somehow both decks are empty, recreate them
        if len(self.current_deck) == 0:
            print("Emergency deck recreation - both decks were empty!")
            self.initialize_decks()
        
        return self.current_deck.pop()
    
    def cards_remaining(self) -> int:
        """Get the number of cards remaining in the current deck"""
        return len(self.current_deck)
    
    def total_cards_remaining(self) -> int:
        """Get the total number of cards remaining in both decks"""
        return len(self.current_deck) + len(self.backup_deck)

class Hand:
    def __init__(self):
        self.cards: List[Card] = []
        self.bet = 0
        self.stood = False
        self.doubled = False
    
    def add_card(self, card: Card):
        self.cards.append(card)
    
    def value(self) -> int:
        """Calculate the best value of the hand"""
        values = [0]
        for card in self.cards:
            new_values = []
            for current_value in values:
                for card_value in card.value():
                    new_values.append(current_value + card_value)
            values = new_values
        
        # Find the best value that doesn't bust
        valid_values = [v for v in values if v <= 21]
        if valid_values:
            return max(valid_values)
        return min(values)  # If all bust, return the minimum
    
    def is_blackjack(self) -> bool:
        """Check if hand is a blackjack (21 with 2 cards)"""
        return len(self.cards) == 2 and self.value() == 21
    
    def is_bust(self) -> bool:
        """Check if hand is bust (over 21)"""
        return self.value() > 21
    
    def can_split(self) -> bool:
        """Check if hand can be split"""
        if len(self.cards) != 2:
            return False
        return self.cards[0].rank == self.cards[1].rank
