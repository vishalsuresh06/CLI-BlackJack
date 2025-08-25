#!/usr/bin/env python3
"""
Main entry point for the Blackjack game
"""

from game import BlackjackGame

def main():
    """Main function to start the game"""
    game = BlackjackGame()
    game.run()

if __name__ == "__main__":
    main()
