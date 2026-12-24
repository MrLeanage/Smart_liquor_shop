from app.modules.bills.models.bill_model import Bill
from app.modules.bills.models.sales_item_model import SalesItem
from app.extensions import db


def get_bill_by_no(bill_no):

    connection = None
    cursor = None

    try:
        bill = Bill.query.filter_by(BNo=bill_no).first()

        if not bill:
            return {
                "exists": False,
                "message": "Bill not found",
                "bill": None
            }

        items = SalesItem.query.filter_by(SIBNo=bill_no).all()

        # -------------------------------
        # STEP 1: Total items (based on quantity)
        # -------------------------------
        total_items = sum(item.SIQuantity for item in items)

        # -------------------------------
        # STEP 2: Get total assigned tags
        # -------------------------------
        connection = db.engine.raw_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT COUNT(*) AS total_assigned
            FROM salesItemTagRegister
            WHERE salesItemId IN (
                SELECT SIID FROM salesItem WHERE SIBNo = %s
            )
        """, (bill_no,))

        result = cursor.fetchone()
        total_assigned = result["total_assigned"] if result else 0

        # -------------------------------
        # STEP 3: Calculate locked/unlocked
        # -------------------------------
        unlocked_items = total_assigned
        locked_items = total_items - total_assigned

        # Safety (avoid negative values)
        if locked_items < 0:
            locked_items = 0

        # -------------------------------
        # RESPONSE
        # -------------------------------
        return {
            "exists": True,
            "message": "Bill found",
            "bill": {
                "billNo": bill.BNo,
                "cashierId": bill.BCashierID,
                "billDate": bill.BDate.isoformat() if bill.BDate else None,
                "billTime": str(bill.BTime) if bill.BTime else None,
                "clearance": bill.BClearance,

                "summary": {
                    "totalItems": total_items,
                    "unlockedItems": unlocked_items,
                    "lockedItems": locked_items
                },

                "items": [
                    {
                        "productId": item.SIPID,
                        "name": item.SIPName,
                        "weight": item.SIWeight,
                        "quantity": item.SIQuantity,
                        "unitPrice": item.SIUnitPrice,
                        "totalAmount": item.SITotalAmount,
                        "type": item.SIType,
                        "unlockStatus": item.SIItemUnlockStatus
                    }
                    for item in items
                ]
            }
        }

    except Exception as e:
        return {
            "exists": False,
            "message": str(e),
            "bill": None
        }

    finally:
        try:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
        except:
            pass