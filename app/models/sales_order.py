from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.utils.logger import setup_logger

models_logger = setup_logger('models_logger', 'models')


class SalesOrder(db.Model):
    """
    ORM model for the ``articence.sales_orders`` table.

    Attributes:
        sales_id:      Primary key, auto-incremented.
        sales_number:  Unique business number identifying the order.
        date:          Date the order was placed.
        productid:     Identifier of the product sold.
        customer_id:   Identifier of the purchasing customer.
        sales_amount:  Monetary value of the sale (up to 10 digits, 2 decimal places).
        origin:        Optional text describing the source of the sale.
    """

    __tablename__ = 'sales_orders'
    __table_args__ = {'schema': 'articence'}

    sales_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    sales_number = db.Column(db.Integer, nullable=False)
    date = db.Column(db.Date, nullable=False)
    productid = db.Column(db.Integer, nullable=False)
    customer_id = db.Column(db.Integer, nullable=False)
    sales_amount = db.Column(db.Numeric(10, 2), nullable=False)
    origin = db.Column(db.Text, nullable=True)

    # ------------------------------------------------------------------
    # Static helpers
    # ------------------------------------------------------------------

    @staticmethod
    def create_sales_order(
        sales_number: int,
        date,
        productid: int,
        customer_id: int,
        sales_amount: float,
        origin: str | None = None,
    ) -> 'SalesOrder | None':
        """Create and persist a new SalesOrder; returns the instance or None on error."""
        try:
            order = SalesOrder(
                sales_number=sales_number,
                date=date,
                productid=productid,
                customer_id=customer_id,
                sales_amount=sales_amount,
                origin=origin,
            )
            db.session.add(order)
            db.session.commit()
            return order
        except SQLAlchemyError as e:
            db.session.rollback()
            models_logger.error(f'Error creating sales order: {e}')
            return None

    @staticmethod
    def get_sales_order_by_id(sales_id: int) -> 'SalesOrder | None':
        """Retrieve a SalesOrder by primary key; returns None on error."""
        try:
            return SalesOrder.query.get(sales_id)
        except SQLAlchemyError as e:
            models_logger.error(f'Error retrieving sales order: {e}')
            return None
