# test_bank_account.py
import pytest
from bank_account import BankAccount, MockCurrencyService, RealCurrencyService

class TestBankAccount:
    """Тесты для первой лабораторной работы (без моков)"""
    
    def test_initialization_valid_parameters(self):
        account = BankAccount("Иван Иванов", 1000.0)
        assert account.account_holder == "Иван Иванов"
        assert account.balance == 1000.0
        assert account.is_active == True
        assert account.overdraft_limit == 0.0
        
    def test_initialization_invalid_holder(self):
        with pytest.raises(ValueError, match="Account holder must be a non-empty string"):
            BankAccount("", 1000.0)
        
    def test_initialization_negative_balance(self):
        with pytest.raises(ValueError, match="Initial balance cannot be negative"):
            BankAccount("Иван Иванов", -100.0)
    
    def test_deposit_positive_amount(self):
        account = BankAccount("Иван Иванов", 500.0)
        result = account.deposit(200.0)
        assert result == True
        assert account.balance == 700.0
        
    def test_deposit_inactive_account(self):
        account = BankAccount("Иван Иванов", 0.0)
        account.close_account()
        with pytest.raises(ValueError, match="Cannot deposit to inactive account"):
            account.deposit(200.0)
    
    def test_deposit_invalid_amount(self):
        account = BankAccount("Иван Иванов", 500.0)
        with pytest.raises(ValueError, match="Deposit amount must be positive"):
            account.deposit(-100.0)
    
    def test_withdraw_sufficient_funds(self):
        account = BankAccount("Иван Иванов", 500.0)
        result = account.withdraw(200.0)
        assert result == True
        assert account.balance == 300.0
    
    def test_withdraw_insufficient_funds(self):
        account = BankAccount("Иван Иванов", 100.0)
        with pytest.raises(ValueError, match="Insufficient funds"):
            account.withdraw(200.0)
    
    def test_withdraw_with_overdraft(self):
        account = BankAccount("Иван Иванов", 100.0)
        account.overdraft_limit = 50.0
        result = account.withdraw(120.0)
        assert result == True
        assert account.balance == -20.0
    
    def test_withdraw_invalid_amount(self):
        account = BankAccount("Иван Иванов", 500.0)
        with pytest.raises(ValueError, match="Withdrawal amount must be positive"):
            account.withdraw(-100.0)
    
    def test_transfer_successful(self):
        source_account = BankAccount("Иван Иванов", 1000.0)
        target_account = BankAccount("Петр Петров", 500.0)
        result = source_account.transfer(300.0, target_account)
        assert result == True
        assert source_account.balance == 700.0
        assert target_account.balance == 800.0
    
    def test_transfer_insufficient_funds(self):
        source_account = BankAccount("Иван Иванов", 200.0)
        target_account = BankAccount("Петр Петров", 500.0)
        with pytest.raises(ValueError, match="Insufficient funds"):
            source_account.transfer(300.0, target_account)
    
    def test_transfer_to_same_account(self):
        account = BankAccount("Иван Иванов", 1000.0)
        with pytest.raises(ValueError, match="Cannot transfer to the same account"):
            account.transfer(300.0, account)
    
    def test_close_account_successful(self):
        account = BankAccount("Иван Иванов", 0.0)
        result = account.close_account()
        assert result == True
        assert account.is_active == False
    
    def test_close_account_non_zero_balance(self):
        account = BankAccount("Иван Иванов", 100.0)
        with pytest.raises(ValueError, match="Cannot close account with non-zero balance"):
            account.close_account()
    
    def test_overdraft_limit_setter_valid(self):
        account = BankAccount("Иван Иванов", 500.0)
        account.overdraft_limit = 100.0
        assert account.overdraft_limit == 100.0
    
    def test_overdraft_limit_setter_invalid(self):
        account = BankAccount("Иван Иванов", 500.0)
        with pytest.raises(ValueError, match="Overdraft limit cannot be negative"):
            account.overdraft_limit = -50.0
    
    def test_calculate_interest_positive_balance(self):
        account = BankAccount("Иван Иванов", 1000.0)
        interest = account.calculate_interest(5.0, 30)
        expected_interest = round(1000.0 * (5.0 / 365 / 100) * 30, 2)
        assert interest == expected_interest
    
    def test_calculate_interest_invalid_parameters(self):
        account = BankAccount("Иван Иванов", 1000.0)
        with pytest.raises(ValueError, match="Interest rate cannot be negative"):
            account.calculate_interest(-5.0, 30)
    
    def test_get_transaction_history(self):
        account = BankAccount("Иван Иванов", 1000.0)
        history = account.get_transaction_history()
        assert len(history) == 1
        assert history[0]['type'] == 'ACCOUNT_CREATED'


class TestBankAccountWithMocks:
    """Тесты для второй лабораторной работы (с моками курсов валют)"""
    
    def setup_method(self):
        """Настройка перед каждым тестом"""
        self.mock_service = MockCurrencyService()
    
    def test_transfer_same_currency_with_mock(self):
        """Перевод в одинаковой валюте (мок не используется)"""
        source_account = BankAccount("Иван Иванов", 1000.0, "RUB")
        target_account = BankAccount("Петр Петров", 500.0, "RUB")
        
        result = source_account.transfer(300.0, target_account, self.mock_service)
        assert result == True
        assert source_account.balance == 700.0
        assert target_account.balance == 800.0
    
    def test_transfer_different_currencies_with_mock(self):
        """Перевод между разными валютами с использованием мока"""
        source_account = BankAccount("Иван Иванов", 1000.0, "USD")
        target_account = BankAccount("Петр Петров", 500.0, "RUB")
        
        result = source_account.transfer(100.0, target_account, self.mock_service)
        assert result == True
        assert source_account.balance == 900.0  # 1000 - 100
        assert target_account.balance == 9500.0  # 500 + (100 * 90)
    
    def test_transfer_different_currencies_eur_to_usd(self):
        """Перевод из EUR в USD с использованием мока"""
        source_account = BankAccount("Иван Иванов", 1000.0, "EUR")
        target_account = BankAccount("Петр Петров", 500.0, "USD")
        
        result = source_account.transfer(100.0, target_account, self.mock_service)
        assert result == True
        assert source_account.balance == 900.0  # 1000 - 100
        assert target_account.balance == 618.0  # 500 + (100 * 1.18)
    
    def test_transfer_different_currencies_without_service(self):
        """Попытка перевода между разными валютами без сервиса"""
        source_account = BankAccount("Иван Иванов", 1000.0, "USD")
        target_account = BankAccount("Петр Петров", 500.0, "RUB")
        
        with pytest.raises(ValueError, match="Currency service required for cross-currency transfer"):
            source_account.transfer(100.0, target_account)
    
    def test_get_balance_in_different_currency(self):
        """Получение баланса в другой валюте"""
        account = BankAccount("Иван Иванов", 1000.0, "USD")
        
        balance_in_rub = account.get_balance_in_currency("RUB", self.mock_service)
        assert balance_in_rub == 90000.0  # 1000 * 90.0
        
        balance_in_eur = account.get_balance_in_currency("EUR", self.mock_service)
        assert balance_in_eur == 850.0  # 1000 * 0.85
    
    def test_get_balance_same_currency(self):
        """Получение баланса в той же валюте"""
        account = BankAccount("Иван Иванов", 1000.0, "USD")
        
        balance_in_usd = account.get_balance_in_currency("USD", self.mock_service)
        assert balance_in_usd == 1000.0
    
    def test_mock_service_custom_exchange_rate(self):
        """Тестирование мок-сервиса с кастомным курсом"""
        self.mock_service.set_exchange_rate("USD", "RUB", 95.0)
        
        account = BankAccount("Иван Иванов", 100.0, "USD")
        balance_in_rub = account.get_balance_in_currency("RUB", self.mock_service)
        assert balance_in_rub == 9500.0  # 100 * 95.0
    
    def test_mock_service_unsupported_currency(self):
        """Тестирование ошибки при неподдерживаемой валюте"""
        account = BankAccount("Иван Иванов", 1000.0, "USD")
        
        with pytest.raises(ValueError, match="Unsupported currency"):
            account.get_balance_in_currency("GBP", self.mock_service)
    
    def test_real_currency_service_raises_exception(self):
        """Проверка, что реальный сервис бросает исключение (не используется в тестах)"""
        real_service = RealCurrencyService()
        account = BankAccount("Иван Иванов", 1000.0, "USD")
        
        with pytest.raises(Exception, match="Real API call"):
            account.get_balance_in_currency("RUB", real_service)