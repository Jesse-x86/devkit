# REQUIREMENTS:
# pydantic

from pydantic import SecretStr

REVEAL_LENGTH = 8

class APIKeySecretStr(SecretStr):

    def __str__(self):
        original_val = self.get_secret_value()
        if len(original_val) <= REVEAL_LENGTH:
            return original_val # OR NOT, depend on whether you need more SECRET or more REVEAL
        else:
            return f"...{original_val[-REVEAL_LENGTH:]}"