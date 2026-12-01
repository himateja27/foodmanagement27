import re

from django.core.exceptions import ValidationError


class StrongPasswordValidator:
    def validate(self, password, user=None):
        checks = [
            (len(password) >= 8, 'Password must contain at least 8 characters.'),
            (bool(re.search(r'[A-Z]', password)), 'Password must contain an uppercase letter.'),
            (bool(re.search(r'[a-z]', password)), 'Password must contain a lowercase letter.'),
            (bool(re.search(r'\d', password)), 'Password must contain a number.'),
            (bool(re.search(r'[^A-Za-z0-9\s]', password)), 'Password must contain a special character.'),
        ]
        errors = [message for passed, message in checks if not passed]
        if errors:
            raise ValidationError(errors)

    def get_help_text(self):
        return 'Use 8+ characters with uppercase, lowercase, number, and special characters.'
