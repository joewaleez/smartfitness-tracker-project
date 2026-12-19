"""Adapter pattern (Bonus 1D): the application depends on small ports, third-party libraries stay behind adapters."""
from abc import ABC, abstractmethod
from werkzeug.security import generate_password_hash, check_password_hash


class PasswordHasherPort(ABC):
    """What the User model needs from a password hashing library."""

    @abstractmethod
    def hash(self, password): ...

    @abstractmethod
    def verify(self, stored_hash, password): ...


class WerkzeugPasswordHasher(PasswordHasherPort):
    """Adapts werkzeug.security (generate_password_hash / check_password_hash) to PasswordHasherPort."""

    def hash(self, password):
        return generate_password_hash(password)

    def verify(self, stored_hash, password):
        return check_password_hash(stored_hash, password)


class MailerPort(ABC):
    """What the controllers need from any message sender."""

    @abstractmethod
    def send(self, to, subject, body): ...


_hasher = WerkzeugPasswordHasher()


def get_hasher():
    return _hasher


def set_hasher(hasher):
    """Swap the hashing implementation (used by tests and by deployments that choose another library)."""
    global _hasher
    _hasher = hasher
