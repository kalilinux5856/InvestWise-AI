from app.models.transaction import Transaction


class TransactionRepository:
    """
    Database operations for transactions.
    """

    @staticmethod
    async def create(
        transaction: Transaction,
    ) -> Transaction:
        await transaction.insert()
        return transaction

    @staticmethod
    async def get_by_investment(
        investment_id: str,
    ) -> list[Transaction]:
        return (
            await Transaction.find(
                Transaction.investment_id == investment_id
            ).sort("+transaction_date").to_list()
        )

    @staticmethod
    async def get_by_id(
        transaction_id: str,
    ) -> Transaction | None:
        return await Transaction.get(
            transaction_id
        )

    @staticmethod
    async def update(
        transaction: Transaction,
    ) -> Transaction:
        await transaction.save()
        return transaction

    @staticmethod
    async def delete(
        transaction: Transaction,
    ) -> None:
        await transaction.delete()