import os
from supabase import create_client, Client
from dotenv import load_dotenv
import bcrypt

load_dotenv()

# Initialize Supabase client
url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")

if url and key:
    supabase: Client = create_client(url, key)

    db_user = supabase.auth.sign_in_with_password({
        "email": os.environ.get("SUPABASE_EMAIL"),
        "password": os.environ.get("SUPABASE_PASSWORD")
    })

    print(db_user)
else:
    print("ERROR: Supabase credentials not found. Please set SUPABASE_URL and SUPABASE_KEY environment variables.")
    supabase = None

def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))

def check_user_exists(username: str) -> bool:
    """Check if a user exists"""
    if not supabase:
        print("ERROR: Database not configured")
        return False
    
    try:
        response = supabase.table("accounts").select("user_name").eq("user_name", username).execute()
        return len(response.data) > 0
    except Exception as e:
        print(f"Error checking user: {e}")
        return False

def create_user(username: str, password: str, name: str) -> bool:
    """Create a new user account"""
    if not supabase:
        print("ERROR: Database not configured")
        return False
    
    try:
        # Check if user already exists
        if check_user_exists(username):
            print("User already exists")
            return False

        # Hash the password
        hashed_password = hash_password(password)
        
        # Insert new user
        response = supabase.table("accounts").insert({
            "user_name": username,
            "password": hashed_password,
            "name": name,
            "balance": 2000
        }).execute()
        
        if len(response.data) > 0:
            print(f"User {username} created successfully!")
            return True
        else:
            print("Failed to create user")
            return False
            
    except Exception as e:
        error_msg = str(e)
        if "row-level security policy" in error_msg.lower():
            print("ERROR: Row Level Security (RLS) is blocking user creation.")
            print("\nTo fix this, you need to either:")
            print("1. Disable RLS on the accounts table:")
            print("   ALTER TABLE accounts DISABLE ROW LEVEL SECURITY;")
            print("\n2. Or create a policy to allow inserts:")
            print("   CREATE POLICY \"Enable insert for all users\" ON accounts FOR INSERT WITH CHECK (true);")
            print("\n3. Or create a policy to allow all operations:")
            print("   CREATE POLICY \"Enable all operations\" ON accounts FOR ALL USING (true) WITH CHECK (true);")
            print("\nRun these commands in your Supabase SQL editor.")
        else:
            print(f"Error creating user: {e}")
        return False

def validate_account(username: str, password: str) -> bool:
    """Validate username and password combination"""
    if not supabase:
        print("ERROR: Database not configured")
        return False
    
    try:
        response = supabase.table("accounts").select("*").eq("user_name", username).execute()
        
        if len(response.data) > 0:
            user_data = response.data[0]
            stored_password = user_data['password']
            
            if verify_password(password, stored_password):
                print(f"Welcome back, {user_data['name']}!")
                return True
            else:
                print("Invalid password")
                return False
        else:
            print("User not found")
            return False
            
    except Exception as e:
        error_msg = str(e)
        if "row-level security policy" in error_msg.lower():
            print("ERROR: Row Level Security (RLS) is blocking user access.")
            print("\nTo fix this, you need to either:")
            print("1. Disable RLS on the accounts table:")
            print("   ALTER TABLE accounts DISABLE ROW LEVEL SECURITY;")
            print("\n2. Or create a policy to allow selects:")
            print("   CREATE POLICY \"Enable select for all users\" ON accounts FOR SELECT USING (true);")
            print("\nRun these commands in your Supabase SQL editor.")
        else:
            print(f"Error validating account: {e}")
        return False

def get_user_data(username: str) -> tuple:
    """Get user data (name and balance)"""
    if not supabase:
        print("ERROR: Database not configured")
        return username, 2000
    
    try:
        response = supabase.table("accounts").select("name, balance").eq("user_name", username).execute()
        
        if len(response.data) > 0:
            user_data = response.data[0]
            return user_data['name'], user_data['balance']
        else:
            return username, 2000
            
    except Exception as e:
        print(f"Error getting user data: {e}")
        return username, 2000

def update_balance(username: str, new_balance: int) -> bool:
    """Update user's balance"""
    if not supabase:
        print("ERROR: Database not configured")
        return False
    
    try:
        # First, verify the user exists and get current balance for debugging
        current_response = supabase.table("accounts").select("balance").eq("user_name", username).execute()
        if len(current_response.data) == 0:
            print(f"ERROR: User '{username}' not found for balance update")
            return False
        
        current_balance = current_response.data[0]['balance']
        print(f"DEBUG: Updating balance for {username}: {current_balance} -> {new_balance}")
        
        # Perform the update
        response = supabase.table("accounts").update({"balance": new_balance}).eq("user_name", username).execute()
        
        # Check if the update was successful
        # Note: Supabase update() doesn't always return data, so we need to verify differently
        if hasattr(response, 'data'):
            # Verify the update by checking the current balance
            verify_response = supabase.table("accounts").select("balance").eq("user_name", username).execute()
            if len(verify_response.data) > 0:
                updated_balance = verify_response.data[0]['balance']
                if updated_balance == new_balance:
                    print(f"SUCCESS: Balance updated to ${new_balance}")
                    return True
                else:
                    print(f"ERROR: Balance update failed. Expected: {new_balance}, Actual: {updated_balance}")
                    return False
            else:
                print("ERROR: Could not verify balance update")
                return False
        else:
            print("ERROR: No response data from update operation")
            return False
            
    except Exception as e:
        error_msg = str(e)
        if "row-level security policy" in error_msg.lower():
            print("ERROR: Row Level Security (RLS) is blocking balance updates.")
            print("\nTo fix this, you need to either:")
            print("1. Disable RLS on the accounts table:")
            print("   ALTER TABLE accounts DISABLE ROW LEVEL SECURITY;")
            print("\n2. Or create a policy to allow updates:")
            print("   CREATE POLICY \"Enable update for all users\" ON accounts FOR UPDATE USING (true) WITH CHECK (true);")
            print("\n3. Or create a policy to allow all operations:")
            print("   CREATE POLICY \"Enable all operations\" ON accounts FOR ALL USING (true) WITH CHECK (true);")
            print("\nRun these commands in your Supabase SQL editor.")
        else:
            print(f"Error updating balance: {e}")
        return False