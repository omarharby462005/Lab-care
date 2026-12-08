from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from services.domain.discount_service import DiscountService

discounts_bp = Blueprint('discounts', __name__, url_prefix='/discounts')

@discounts_bp.route('/')
@login_required
def list_discounts():
    discounts = DiscountService.get_all_discounts()
    return render_template('discounts/list.html', discounts=discounts)

@discounts_bp.route('/create', methods=['POST'])
@login_required
def create_discount():
    name = request.form.get('name')
    percentage = request.form.get('percentage')
    trigger_keyword = request.form.get('trigger_keyword')

    _, msg = DiscountService.create_discount(name, percentage, trigger_keyword)
    flash(msg, 'success')
    return redirect(url_for('discounts.list_discounts'))

@discounts_bp.route('/<int:discount_id>/toggle', methods=['POST'])
@login_required
def toggle_discount(discount_id):
    _, msg = DiscountService.toggle_discount(discount_id)
    flash(msg, 'success')
    return redirect(url_for('discounts.list_discounts'))

@discounts_bp.route('/<int:discount_id>/delete', methods=['POST'])
@login_required
def delete_discount(discount_id):
    _, msg = DiscountService.delete_discount(discount_id)
    flash(msg, 'success')
    return redirect(url_for('discounts.list_discounts'))