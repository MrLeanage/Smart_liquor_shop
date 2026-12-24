import requests
from config import GET_BILL_URL, VALIDATE_URL, ASSIGN_URL


def safe_request(func):
    try:
        response = func()
        return response.json()
    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }


def get_bill(bill_no):
    return safe_request(lambda: requests.get(f"{GET_BILL_URL}/{bill_no}"))


def validate_tag(bill_no, tag_id):
    return safe_request(lambda: requests.post(VALIDATE_URL, json={
        "billNo": bill_no,
        "tagId": tag_id
    }))


def assign_tag(bill_no, tag_id):
    return safe_request(lambda: requests.post(ASSIGN_URL, json={
        "billNo": bill_no,
        "tagId": tag_id
    }))