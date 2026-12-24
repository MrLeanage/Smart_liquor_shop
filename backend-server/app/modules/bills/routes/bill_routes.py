from flask import Blueprint, jsonify
from app.modules.bills.services.bill_service import get_bill_by_no

bill_api = Blueprint("bill_api", __name__)

@bill_api.route("/<bill_no>", methods=["GET"])
def get_bill(bill_no):
    bill = get_bill_by_no(bill_no)
    if not bill:
        return jsonify({"message": "Bill not found"}), 404
    return jsonify(bill), 200
