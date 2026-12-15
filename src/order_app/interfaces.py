"""Интерфейсы (протоколы) внешних зависимостей и базовая реализация."""

from typing import Protocol


class PaymentGateway(Protocol):
    """Интерфейс платёжного шлюза для внедрения зависимостей и подмены mock-объектами."""

    def charge(self, amount: float) -> bool: ...


class DefaultPaymentGateway:
    """Стандартная реализация платёжного шлюза с проверкой лимита транзакции."""

    def __init__(self, max_limit: float = 100_000.0) -> None:
        self.max_limit = max_limit

    def charge(self, amount: float) -> bool:
        """Списывает указанную сумму, если она положительна и не превышает лимит."""
        if amount <= 0:
            raise ValueError("Сумма списания должна быть больше нуля")
        return amount <= self.max_limit
