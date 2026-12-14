import logging
from models.models import Discount, db

logger = logging.getLogger(__name__)

class DiscountService:
    @staticmethod
    def get_all_discounts():
        return Discount.query.order_by(Discount.id.desc()).all()

    @staticmethod
    def create_discount(name: str, percentage: float, trigger_keyword: str = None):
        try:
            discount = Discount(
                name=name.strip(),
                percentage=float(percentage),
                trigger_keyword=trigger_keyword.strip() if trigger_keyword else None,
                is_active=True
            )
            db.session.add(discount)
            db.session.commit()
            return discount, "تم إضافة الخصم بنجاح"
        except Exception as e:
            db.session.rollback()
            logger.exception("Failed to create discount: %s", e)
            return None, "حدث خطأ أثناء إضافة الخصم"

    @staticmethod
    def toggle_discount(discount_id: int):
        discount = db.session.get(Discount, discount_id)
        if not discount:
            return False, "الخصم غير موجود"
        discount.is_active = not discount.is_active
        db.session.commit()
        return True, "تم تعديل حالة الخصم"

    @staticmethod
    def delete_discount(discount_id: int):
        discount = db.session.get(Discount, discount_id)
        if not discount:
            return False, "الخصم غير موجود"
        db.session.delete(discount)
        db.session.commit()
        return True, "تم حذف الخصم بنجاح"

    @staticmethod
    def get_active_discounts_context():
        """
        تجهيز الخصومات النشطة لنقلها لنظام الـ Prompt في الذكاء الاصطناعي
        """
        try:
            active_discounts = Discount.query.filter_by(is_active=True).all()
            if not active_discounts:
                return "No active discounts are available. Use original prices."

            lines = ["Active dynamic discounts:"]
            for d in active_discounts:
                keyword = (d.trigger_keyword or "").strip()
                keyword_hint = f" (Trigger when patient mentions: {keyword})" if keyword else " (General discount; no trigger required)"
                lines.append(f"- {d.name}: {d.percentage}%{keyword_hint}")

            return "\n".join(lines)
        except Exception:
            logger.exception("Failed to build discounts context")
            return "No active discounts could be verified. Use original prices."