"""
Password generation and strength utilities
"""

import secrets
import string
import re
import config


def generate_strong_password(length: int = 16) -> str:
    """Generate a strong random password"""
    alphabet = string.ascii_letters + string.digits + string.punctuation
    
    # Ensure at least one of each type
    password = [
        secrets.choice(string.ascii_lowercase),
        secrets.choice(string.ascii_uppercase),
        secrets.choice(string.digits),
        secrets.choice(string.punctuation)
    ]
    
    # Fill the rest randomly
    for _ in range(length - 4):
        password.append(secrets.choice(alphabet))
    
    # Shuffle
    secrets.SystemRandom().shuffle(password)
    return ''.join(password)


def calculate_password_strength(password: str) -> tuple:
    """
    Calculate password strength
    
    Returns:
        tuple: (strength_label, color_code)
            strength_label: "Weak", "Medium", or "Strong"
            color_code: Hex color code for display
    """
    score = 0
    
    # Length checks
    if len(password) >= 8:
        score += 1
    if len(password) >= 12:
        score += 1
    if len(password) >= 16:
        score += 1
    
    # Character type checks
    if re.search(r'[a-z]', password):
        score += 1
    if re.search(r'[A-Z]', password):
        score += 1
    if re.search(r'[0-9]', password):
        score += 1
    if re.search(r'[^a-zA-Z0-9]', password):
        score += 1
    
    # Determine strength
    if score <= 2:
        return ("Weak", "#ef4444")
    elif score <= 5:
        return ("Medium", "#f59e0b")
    else:
        return ("Strong", "#10b981")


def validate_password(password: str) -> tuple:
    """
    Validate password meets minimum requirements
    
    Returns:
        tuple: (is_valid, error_message)
    """
    if len(password) < config.MIN_PASSWORD_LENGTH:
        return (False, f"Password must be at least {config.MIN_PASSWORD_LENGTH} characters long")
    return (True, None)



