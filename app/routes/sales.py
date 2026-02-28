from datetime import datetime

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.utils import secure_filename

from app.extensions import db
from app.models import SalesOrder
from app.tasks import process_file_upload
from app.utils.logger import setup_logger

sales_bp = Blueprint('sales', __name__)
route_logger = setup_logger('route_logger', 'app')

# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

@sales_bp.route('/test', methods=['GET'])
def test():
    """Simple health-check endpoint."""
    route_logger.info('Health check called')
    return 'Test route is working!'


# ---------------------------------------------------------------------------
# Sales order CRUD
# ---------------------------------------------------------------------------

@sales_bp.route('/api/sales', methods=['POST'])
def create_sales_order():
    """
    Create a single sales order from a JSON payload.

    Expected fields: sales_number, date (YYYY-MM-DD), productid,
                     customer_id, sales_amount, origin.

    Returns 201 on success, 400 for validation errors, 500 on server error.
    """
    try:
        data = request.get_json(force=True)

        required_fields = ['sales_number', 'date', 'productid', 'customer_id', 'sales_amount', 'origin']
        if not all(field in data for field in required_fields):
            route_logger.warning('Missing required fields in request payload.')
            return jsonify({'error': 'Missing required fields.'}), 400

        try:
            order_date = datetime.strptime(data['date'], '%Y-%m-%d')
        except ValueError:
            route_logger.warning('Invalid date format received.')
            return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD.'}), 400

        if not isinstance(data['productid'], int) or not isinstance(data['customer_id'], int):
            route_logger.warning('productid and customer_id must be integers.')
            return jsonify({'error': 'productid and customer_id must be integers.'}), 400

        if not isinstance(data['sales_amount'], (int, float)) or not isinstance(data['sales_number'], (int, float)):
            route_logger.warning('sales_amount and sales_number must be numbers.')
            return jsonify({'error': 'sales_amount and sales_number must be numbers.'}), 400

        new_order = SalesOrder(
            sales_number=data['sales_number'],
            date=order_date,
            productid=data['productid'],
            customer_id=data['customer_id'],
            sales_amount=data['sales_amount'],
            origin=data['origin'],
        )
        db.session.add(new_order)
        db.session.commit()
        route_logger.info(f'Sales order created: {new_order.sales_number}')
        return jsonify({'message': 'Sales order created successfully!'}), 201

    except SQLAlchemyError as e:
        db.session.rollback()
        route_logger.error(f'Database error: {e}')
        return jsonify({'error': 'Database error.', 'details': str(e)}), 500

    except Exception as e:
        route_logger.error(f'Unexpected error: {e}')
        return jsonify({'error': 'An unexpected error occurred.', 'details': str(e)}), 500


@sales_bp.route('/api/sales/upload', methods=['POST'])
def upload_sales_file():
    """
    Accept a CSV file and enqueue it for async processing via Celery.

    Returns 202 Accepted with a task_id for status tracking.
    """
    try:
        if 'file' not in request.files:
            route_logger.warning('No file part in request.')
            return jsonify({'error': 'No file part'}), 400

        file = request.files['file']
        if file.filename == '':
            route_logger.warning('No file selected.')
            return jsonify({'error': 'No selected file'}), 400

        file_name = secure_filename(file.filename)
        file_data = file.read()

        if not file_data:
            route_logger.warning('Uploaded file is empty.')
            return jsonify({'error': 'File is empty'}), 400

        task = process_file_upload.delay(file_data, file_name)
        return jsonify({'task_id': task.id}), 202

    except Exception as e:
        route_logger.error(f'Error processing file upload: {e}')
        return jsonify({'error': 'An error occurred while processing the file.'}), 500


@sales_bp.route('/api/sales/<int:sales_number>', methods=['GET'])
def get_sales_order(sales_number: int):
    """
    Retrieve a sales order by its sales_number.

    Returns 200 with order data, 400 for invalid input, 404 if not found.
    """
    try:
        if sales_number <= 0:
            route_logger.warning(f'Invalid sales number: {sales_number}')
            return jsonify({'error': 'Invalid sales number. Must be a positive integer.'}), 400

        order = SalesOrder.query.filter_by(sales_number=sales_number).first()
        if not order:
            route_logger.warning(f'Order {sales_number} not found.')
            return jsonify({'error': 'Order not found'}), 404

        return jsonify({
            'sales_number': order.sales_number,
            'date': order.date,
            'productid': order.productid,
            'customer_id': order.customer_id,
            'sales_amount': str(order.sales_amount),
            'origin': str(order.origin),
        }), 200

    except SQLAlchemyError as e:
        route_logger.error(f'Database error: {e}')
        return jsonify({'error': 'Database error.', 'details': str(e)}), 500

    except Exception as e:
        route_logger.error(f'Unexpected error: {e}')
        return jsonify({'error': 'An unexpected error occurred.', 'details': str(e)}), 500


@sales_bp.route('/api/sales/report', methods=['GET'])
def get_all_sales_orders():
    """
    Return all sales orders as a JSON array.

    Returns 200 with an array (possibly empty) on success.
    """
    try:
        orders = SalesOrder.query.all()
        if not orders:
            route_logger.info('No sales orders found.')
            return jsonify([]), 200

        result = [
            {
                'sales_number': o.sales_number,
                'date': o.date,
                'productid': o.productid,
                'customer_id': o.customer_id,
                'sales_amount': str(o.sales_amount),
                'origin': str(o.origin),
            }
            for o in orders
        ]
        return jsonify(result), 200

    except SQLAlchemyError as e:
        route_logger.error(f'Database error: {e}')
        return jsonify({'error': 'Database error.', 'details': str(e)}), 500

    except Exception as e:
        route_logger.error(f'Unexpected error: {e}')
        return jsonify({'error': 'An unexpected error occurred.', 'details': str(e)}), 500
