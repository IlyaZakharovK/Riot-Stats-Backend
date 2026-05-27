class AppError(Exception):
    """Базовая ошибка приложения."""


class RiotApiError(AppError):
    """Базовая ошибка Riot API."""


class RiotApiKeyExpired(RiotApiError):
    """Riot API key invalid or expired."""


class RiotRateLimited(RiotApiError):
    """Riot API rate limit exceeded."""


class RiotNotFound(RiotApiError):
    """Requested Riot entity not found."""


class RiotTemporaryError(RiotApiError):
    """Temporary Riot API failure."""


class PlayerNotFound(AppError):
    """Player not found in local database."""