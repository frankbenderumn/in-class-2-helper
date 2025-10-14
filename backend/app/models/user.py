from datetime import datetime
from enum import Enum
from passlib.hash import bcrypt
from tortoise import fields, models


class User(models.Model):
    """User model with password hashing using passlib (bcrypt)."""

    user_id = fields.IntField(pk=True)
    username = fields.CharField(max_length=50, unique=True)
    email = fields.CharField(max_length=255, unique=True)
    email_normalized = fields.CharField(max_length=255, null=True)

    fname = fields.CharField(max_length=50)
    lname = fields.CharField(max_length=50)

    digest = fields.CharField(max_length=128)

    activated_at = fields.DatetimeField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    def set_password(self, raw_password: str):
        """Hashes and stores the given password."""
        self.digest = bcrypt.hash(raw_password)

    def verify_password(self, raw_password: str) -> bool:
        """Verifies a password against the stored digest."""
        return bcrypt.verify(raw_password, self.digest)

    class Meta:
        table = "users"

    def __str__(self):
        return f"<User {self.username}>"
