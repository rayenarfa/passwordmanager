#!/usr/bin/env python3
"""
Script to seed test.pwm file with fake password data for screenshots
"""

import os
import crypto
import password_utils

# Realistic fake data for screenshots
FAKE_SERVICES = [
    {"service": "Gmail", "username": "john.doe@gmail.com", "password": "MySecureP@ss123!"},
    {"service": "GitHub", "username": "johndoe", "password": "GitHub2024#Secure"},
    {"service": "Amazon", "username": "john.doe@email.com", "password": "ShopSecure$99"},
    {"service": "Netflix", "username": "johndoe@email.com", "password": "StreamWatch!2024"},
    {"service": "PayPal", "username": "john.doe@email.com", "password": "PayPal$ecure123"},
    {"service": "Facebook", "username": "john.doe@email.com", "password": "FaceBook@2024"},
    {"service": "Twitter", "username": "@johndoe", "password": "TweetSecure#2024"},
    {"service": "LinkedIn", "username": "john.doe@email.com", "password": "LinkedIn2024!Pro"},
    {"service": "Instagram", "username": "@johndoe_insta", "password": "InstaGram$ecure99"},
    {"service": "Bank of America", "username": "johndoe", "password": "BankSecure@2024"},
    {"service": "Chase Bank", "username": "john.doe@email.com", "password": "ChaseBank#Secure"},
    {"service": "Spotify", "username": "johndoe@email.com", "password": "MusicLover2024!"},
    {"service": "Discord", "username": "JohnDoe#1234", "password": "Discord$ecure2024"},
    {"service": "Steam", "username": "johndoe_gamer", "password": "SteamGames!2024"},
    {"service": "Dropbox", "username": "john.doe@email.com", "password": "DropBox$ecure123"},
    {"service": "Microsoft", "username": "john.doe@outlook.com", "password": "Microsoft2024#"},
    {"service": "Apple ID", "username": "john.doe@icloud.com", "password": "AppleID$ecure99"},
    {"service": "Adobe Creative Cloud", "username": "john.doe@email.com", "password": "Adobe2024!Pro"},
    {"service": "Zoom", "username": "john.doe@email.com", "password": "ZoomMeeting$2024"},
    {"service": "Slack", "username": "john.doe@email.com", "password": "SlackWork#2024"},
]

def seed_test_file(file_path="test.pwm", master_password="test123", username="Test User"):
    """
    Seed the test.pwm file with fake password data
    
    Args:
        file_path: Path to the .pwm file
        master_password: Master password for encryption
        username: Username for the account
    """
    print(f"Seeding {file_path} with fake data...")
    
    # Check if file exists and get salt
    existing_salt = None
    if os.path.exists(file_path):
        try:
            existing_salt = crypto.get_salt_from_file(file_path)
            print(f"Found existing file, using existing salt")
        except Exception as e:
            print(f"Could not read existing file: {e}")
            print("Creating new file...")
    else:
        print(f"Creating new file...")
    
    # Create data structure
    data = {
        "username": username,
        "passwords": FAKE_SERVICES.copy()
    }
    
    # Generate some additional random passwords for variety
    import random
    additional_services = [
        "Reddit", "YouTube", "Twitch", "TikTok", "Pinterest",
        "eBay", "Etsy", "Shopify", "Walmart", "Target"
    ]
    
    for service in additional_services[:5]:  # Add 5 more random ones
        username_variants = [
            f"john.doe@{service.lower()}.com",
            f"johndoe_{service.lower()}",
            f"john_doe_{random.randint(100, 999)}"
        ]
        data["passwords"].append({
            "service": service,
            "username": random.choice(username_variants),
            "password": password_utils.generate_strong_password(random.randint(12, 20))
        })
    
    # Shuffle for more realistic appearance
    random.shuffle(data["passwords"])
    
    # Save encrypted data
    try:
        crypto.save_to_file(file_path, data, master_password, existing_salt)
        print(f"Successfully seeded {file_path}")
        print(f"  - Username: {username}")
        print(f"  - Total passwords: {len(data['passwords'])}")
        print(f"  - Master password: {master_password}")
        print(f"\nYou can now open the app and login with:")
        print(f"  File: {file_path}")
        print(f"  Password: {master_password}")
    except Exception as e:
        print(f"Error seeding file: {e}")
        return False
    
    return True

if __name__ == "__main__":
    # Seed the test.pwm file
    seed_test_file("test.pwm", master_password="test123", username="Test User")

