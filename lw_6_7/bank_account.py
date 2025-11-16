# bank_account.py
from abc import ABC, abstractmethod

class CurrencyService(ABC):
    """Абстрактный класс для сервиса курсов валют"""
    
    @abstractmethod
    def get_exchange_rate(self, from_currency: str, to_currency: str) -> float:
        pass

class RealCurrencyService(CurrencyService):
    """Реальный сервис, обращающийся к внешнему API (заглушка)"""
    
    def get_exchange_rate(self, from_currency: str, to_currency: str) -> float:
        # В реальной системе здесь был бы вызов к внешнему API
        # Например: https://api.exchangerate-api.com/v4/latest/{from_currency}
        raise Exception("Real API call - use MockCurrencyService for testing")
        # response = requests.get(f"https://api.exchangerate-api.com/v4/latest/{from_currency}")
        # data = response.json()
        # return data['rates'][to_currency]

class MockCurrencyService(CurrencyService):
    """Мок-сервис для тестирования без внешних зависимостей"""
    
    def __init__(self):
        self.exchange_rates = {
            'USD': {'RUB': 90.0, 'EUR': 0.85, 'USD': 1.0},
            'EUR': {'RUB': 95.0, 'USD': 1.18, 'EUR': 1.0},
            'RUB': {'USD': 0.011, 'EUR': 0.0105, 'RUB': 1.0}
        }
    
    def get_exchange_rate(self, from_currency: str, to_currency: str) -> float:
        from_currency = from_currency.upper()
        to_currency = to_currency.upper()
        
        if from_currency not in self.exchange_rates:
            raise ValueError(f"Unsupported currency: {from_currency}")
        if to_currency not in self.exchange_rates[from_currency]:
            raise ValueError(f"Unsupported currency conversion: {from_currency}->{to_currency}")
        
        return self.exchange_rates[from_currency][to_currency]
    
    def set_exchange_rate(self, from_currency: str, to_currency: str, rate: float):
        """Метод для установки курса валюты в моке (для тестирования)"""
        from_currency = from_currency.upper()
        to_currency = to_currency.upper()
        
        if from_currency not in self.exchange_rates:
            self.exchange_rates[from_currency] = {}
        
        self.exchange_rates[from_currency][to_currency] = rate


class BankAccount:
    def __init__(self, account_holder: str, initial_balance: float = 0.0, currency: str = "RUB"):
        if not account_holder or not isinstance(account_holder, str):
            raise ValueError("Account holder must be a non-empty string")
        if initial_balance < 0:
            raise ValueError("Initial balance cannot be negative")
        
        self._account_holder = account_holder
        self._balance = initial_balance
        self._currency = currency
        self._transaction_history = []
        self._is_active = True
        self._overdraft_limit = 0.0
        
        self._add_transaction("ACCOUNT_CREATED", initial_balance)

    @property
    def account_holder(self) -> str:
        return self._account_holder

    @property
    def balance(self) -> float:
        return self._balance

    @property
    def currency(self) -> str:
        return self._currency

    @property
    def is_active(self) -> bool:
        return self._is_active

    @property
    def overdraft_limit(self) -> float:
        return self._overdraft_limit

    @overdraft_limit.setter
    def overdraft_limit(self, limit: float):
        if limit < 0:
            raise ValueError("Overdraft limit cannot be negative")
        self._overdraft_limit = limit
        self._add_transaction("OVERDRAFT_SET", limit)

    def deposit(self, amount: float, currency_service: CurrencyService = None) -> bool:
        """Внесение средств с возможностью конвертации валют"""
        if not self._is_active:
            raise ValueError("Cannot deposit to inactive account")
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        
        # Если передан сервис валют, можно добавить логику конвертации
        # В текущей реализации просто добавляем сумму
        self._balance += amount
        self._add_transaction("DEPOSIT", amount)
        return True

    def withdraw(self, amount: float) -> bool:
        if not self._is_active:
            raise ValueError("Cannot withdraw from inactive account")
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        
        available_balance = self._balance + self._overdraft_limit
        if amount > available_balance:
            raise ValueError("Insufficient funds")
        
        self._balance -= amount
        self._add_transaction("WITHDRAWAL", -amount)
        return True

    def transfer(self, amount: float, target_account: 'BankAccount', 
                 currency_service: CurrencyService = None) -> bool:
        """Перевод средств с поддержкой разных валют"""
        if not self._is_active or not target_account.is_active:
            raise ValueError("Both accounts must be active for transfer")
        if amount <= 0:
            raise ValueError("Transfer amount must be positive")
        if self is target_account:
            raise ValueError("Cannot transfer to the same account")
        
        if self.currency == target_account.currency:
            # Если валюты одинаковые - обычный перевод
            self.withdraw(amount)
            target_account.deposit(amount)
        else:
            # Если валюты разные - нужен сервис конвертации
            if currency_service is None:
                raise ValueError("Currency service required for cross-currency transfer")
            
            exchange_rate = currency_service.get_exchange_rate(self.currency, target_account.currency)
            converted_amount = amount * exchange_rate
            
            self.withdraw(amount)
            target_account.deposit(converted_amount)
            
            self._add_transaction("CROSS_CURRENCY_TRANSFER", -amount, 
                                f"To {target_account.account_holder} ({target_account.currency})")
            return True
        
        self._add_transaction("TRANSFER_OUT", -amount, target_account.account_holder)
        return True

    def close_account(self) -> bool:
        if not self._is_active:
            raise ValueError("Account is already closed")
        
        if self._balance != 0:
            raise ValueError("Cannot close account with non-zero balance")
        
        self._is_active = False
        self._add_transaction("ACCOUNT_CLOSED", 0)
        return True

    def get_transaction_history(self) -> list:
        return self._transaction_history.copy()

    def calculate_interest(self, annual_rate: float, days: int) -> float:
        if not self._is_active:
            raise ValueError("Cannot calculate interest for inactive account")
        if annual_rate < 0:
            raise ValueError("Interest rate cannot be negative")
        if days <= 0:
            raise ValueError("Number of days must be positive")
        
        daily_rate = annual_rate / 365 / 100
        interest = self._balance * daily_rate * days
        return round(interest, 2)

    def get_balance_in_currency(self, target_currency: str, 
                              currency_service: CurrencyService) -> float:
        """Получить баланс в другой валюте"""
        if self.currency == target_currency:
            return self._balance
        
        exchange_rate = currency_service.get_exchange_rate(self.currency, target_currency)
        return round(self._balance * exchange_rate, 2)

    def _add_transaction(self, transaction_type: str, amount: float, description: str = ""):
        transaction = {
            'type': transaction_type,
            'amount': amount,
            'balance_after': self._balance,
            'description': description,
            'timestamp': "SIMULATED_TIMESTAMP"
        }
        self._transaction_history.append(transaction)