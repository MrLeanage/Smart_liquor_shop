from flask import Blueprint, request, jsonify
from app.modules.bills.services.scan_service import validate_tag_for_bill, assign_tag_to_bill

scan_api = Blueprint("scan_api", __name__)


@scan_api.route("/scan/validate", methods=["POST"])
def validate_scan():
    data = request.get_json()

    bill_no = data.get("billNo")
    tag_id = data.get("tagId")

    if not bill_no or not tag_id:
        return jsonify({
            "success": False,
            "message": "billNo and tagId are required"
        }), 400

    result = validate_tag_for_bill(bill_no, tag_id)

    return jsonify(result)

@scan_api.route('/scan/assign', methods=['POST'])
def assign():
    data = request.get_json()

    result = assign_tag_to_bill(
        data.get("billNo"),
        data.get("tagId")
    )

    return jsonify(result)