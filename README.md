# Terminal Blackjack Game

A command-line blackjack game with user authentication and beautiful ASCII card graphics.

## Features

- **User Authentication**: Sign in with existing accounts or create new ones
- **Secure Password Storage**: Passwords are hashed using bcrypt
- **Database Integration**: User data stored in Supabase database
- **Full Blackjack Gameplay**: Complete blackjack rules with all standard options
- **ASCII Card Display**: Beautiful terminal-based card visualization
- **Multiple Game Options**: Hit, Stand, Double Down, Split, Insurance
- **Bankroll Management**: Track money and bets throughout sessions
- **Dual Deck System**: Continuous shuffle system with two standard decks

## Setup

### Prerequisites

- Python 3.7 or higher
- Supabase account and project

### Installation

1. Clone or download the project files
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Database Setup

The game requires a Supabase database for user authentication:

1. Create a Supabase account at https://supabase.com
2. Create a new project
3. Create a table called `accounts` with the following columns:
   - `user_name` (text, primary key)
   - `password` (text)
   - `name` (text)
   - `balance` (integer)
4. **Important**: Disable Row Level Security (RLS) on the accounts table:
   ```sql
   ALTER TABLE accounts DISABLE ROW LEVEL SECURITY;
   ```
   Or create policies to allow all operations:
   ```sql
   CREATE POLICY "Enable all operations" ON accounts FOR ALL USING (true) WITH CHECK (true);
   ```
5. Create a `.env` file in the project directory with:
   ```
   SUPABASE_URL=your_supabase_project_url
   SUPABASE_KEY=your_supabase_anon_key
   ```

## How to Play

1. Run the game:
   ```bash
   python main.py
   ```

2. **Authentication**:
   - **Option 1**: Sign in with existing username and password
   - **Option 2**: Create a new account with username, name, and password
   - **Option 3**: Quit the game

3. **Game Rules**:
   - Get as close to 21 as possible without going over
   - Aces are worth 1 or 11 (automatically optimized)
   - Face cards (J, Q, K) are worth 10
   - Dealer must hit until they have at least 17
   - Blackjack pays 3:2
   - Insurance pays 2:1 when dealer shows Ace

4. **Game Actions**:
   - **H**: Hit (draw another card)
   - **S**: Stand (keep current hand)
   - **D**: Double Down (double bet, draw one card, stand)
   - **P**: Split (split pairs into separate hands)
   - **I**: Insurance (bet against dealer blackjack)

## File Structure

- `main.py` - Entry point for the game
- `game.py` - Main game logic and entry point
- `ui.py` - User interface and display functions
- `models.py` - Data models (Card, Deck, Hand)
- `db.py` - Database operations and authentication
- `requirements.txt` - Python dependencies

## Game Features

- **Dual Deck System**: Uses two standard 52-card decks (104 cards total)
- **Continuous Shuffle**: When first deck runs out, switches to second deck
- **Automatic Deck Management**: Seamlessly switches between decks
- **Deck Status Display**: Shows current deck and total cards remaining
- **Split Hands**: Up to 4 hands from splitting pairs
- **Double Down**: Double your bet and draw one more card
- **Insurance**: Bet against dealer blackjack when showing Ace
- **ASCII Graphics**: Beautiful card display in the terminal
- **Persistent Bankroll**: Your balance is saved between sessions

## Database Management

The game uses a sophisticated dual deck system for continuous play:

- **Two Standard Decks**: Each containing 52 cards (104 total cards)
- **Current Deck**: The active deck being used for gameplay
- **Backup Deck**: The second deck ready to be used
- **Seamless Switching**: When current deck runs out, automatically switches to backup deck
- **Continuous Shuffle**: After switching, the old deck is shuffled and becomes the new backup
- **Deck Status**: Players can see both current deck cards and total remaining cards
- **No Interruption**: Deck switching happens automatically without stopping gameplay

### How the Dual Deck System Works:

1. **Initialization**: Two standard 52-card decks are created and shuffled
2. **Current Deck**: First deck is used for drawing cards
3. **Deck Exhaustion**: When current deck runs out of cards
4. **Switch**: Backup deck becomes the current deck
5. **Reshuffle**: Old deck is shuffled and becomes the new backup
6. **Continuous Play**: Process repeats seamlessly

## Security Features

- Passwords are hashed using bcrypt
- Secure password verification
- Input validation and sanitization
- Graceful error handling
- Cloud-based secure storage

## Troubleshooting

### Common Issues

1. **Import Errors**: Make sure all dependencies are installed:
   ```bash
   pip install -r requirements.txt
   ```

2. **Database Connection Issues**: 
   - Check your `.env` file has correct SUPABASE_URL and SUPABASE_KEY
   - Verify your Supabase project is active
   - Ensure the `accounts` table exists with correct schema

3. **Authentication Issues**:
   - Make sure your username and password are correct
   - Check that the database is properly configured

## How to Run

Simply execute:
```bash
python main.py
```

The game will start with authentication and you can begin playing!

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is open source and available under the MIT License.
