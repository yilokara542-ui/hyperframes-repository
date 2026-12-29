"""Fehler mit verständlicher deutscher Meldung für die Oberfläche."""


class AppError(Exception):
    status = 400

    def __init__(self, message: str, hint: str = ""):
        super().__init__(message)
        self.message, self.hint = message, hint


class NotFound(AppError):
    status = 404


class Conflict(AppError):
    status = 409


class CostConfirm(Conflict):
    """Kostenpflichtiger Schritt: Die Oberfläche fragt nach und schickt die bestätigte Grenze mit."""

    def __init__(self, cost: float):
        super().__init__(f"Das kostet voraussichtlich {cost:.2f} $.", "Bitte bestätige die Kosten.")
        self.cost = round(cost, 4)


class NotConfigured(AppError):
    """Eine Integration ist fertig eingebaut, es fehlen nur die Zugangsdaten."""

    status = 424


class ProviderError(AppError):
    status = 502


class JobCancelled(Exception):
    pass
