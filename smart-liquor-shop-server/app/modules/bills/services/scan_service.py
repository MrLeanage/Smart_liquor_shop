from app.extensions import db

def validate_tag_for_bill(bill_no, tag_id):

    connection = None
    cursor = None
    formated_tag_id = tag_id.lstrip("0")

    try:
        connection = db.engine.raw_connection()
        cursor = connection.cursor(dictionary=True)

        # Step 1: Check tag is AVAILABLE
        cursor.execute("""
            SELECT tagId, productId
            FROM tag_register
            WHERE tagId = %s
            AND registeredStatus = 'REGISTERED'
            LIMIT 1
        """, (formated_tag_id,))

        tag = cursor.fetchone()

        if not tag:
            return {
                "success": False,
                "valid": False,
                "message": "Tag not available (already used)"
            }

        product_id = tag["productId"]

        # Step 2: Check bill item
        cursor.execute("""
            SELECT SIPName, SIID
            FROM salesItem
            WHERE SIBNo = %s
            AND SIPID = %s
            LIMIT 1
        """, (bill_no, product_id))

        item = cursor.fetchone()
        itemId = item["SIID"]

        if not itemId:
            return {
                "success": False,
                "valid": False,
                "message": "Product not found in this bill"
            }
        
        # Step 3: Check sales item tag registry
        cursor.execute("""
            SELECT COUNT(*) AS total_items
            FROM salesItemTagRegister
            WHERE salesItemId = %s
            AND tagId = %s
        """, (itemId, formated_tag_id))

        result = cursor.fetchone()
        count = result["total_items"] if result else 0

        if count > 0:
            return {
                "success": False,
                "valid": False,
                "message": "You already scanned this tag!"
            }

        return {
            "success": True,
            "valid": True,
            "message": "Tag is valid for this bill",
            "data": {
                "tagId": tag_id,
                "productId": product_id,
                "productName": item["SIPName"],
                "billNo": bill_no
            }
        }

    except Exception as e:
        return {
            "success": False,
            "valid": False,
            "message": str(e)
        }

    finally:
        try:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
        except:
            pass

def assign_tag_to_bill(bill_no, tag_id):

    connection = None
    cursor = None
    formated_tag_id = tag_id.lstrip("0")

    try:
        connection = db.engine.raw_connection()
        cursor = connection.cursor(dictionary=True)

        connection.start_transaction()

        # Step 1: Validate tag is AVAILABLE
        cursor.execute("""
            SELECT id, tagId, productId
            FROM tag_register
            WHERE tagId = %s
            AND registeredStatus = 'REGISTERED'
            LIMIT 1
        """, (formated_tag_id,))

        tag = cursor.fetchone()

        if not tag:
            connection.rollback()
            return {
                "success": False,
                "message": "Tag invalid"
            }

        product_id = tag["productId"]

        # Step 2: Get an AVAILABLE sales item (VERY IMPORTANT)
        cursor.execute("""
            SELECT SIID, SIPName
            FROM salesItem
            WHERE SIBNo = %s
            AND SIPID = %s
            AND SIItemUnlockStatus = 0
            LIMIT 1
        """, (bill_no, product_id))

        item = cursor.fetchone()

        if not item:
            connection.rollback()
            return {
                "success": False,
                "message": "No available item found for this product"
            }

        sales_item_id = item["SIID"]

        # Step 3: Check sales item tag registry
        cursor.execute("""
            SELECT COUNT(*) AS total_items
            FROM salesItemTagRegister
            WHERE salesItemId = %s
            AND tagId = %s
        """, (sales_item_id, formated_tag_id))

        result = cursor.fetchone()
        count = result["total_items"] if result else 0

        if count > 0:
            return {
                "success": False,
                "valid": False,
                "message": "Tag already unlocked!"
            }

        # Step 4: INSERT into salesItemTagRegister
        cursor.execute("""
            INSERT INTO salesItemTagRegister (salesItemId, tagId)
            VALUES (%s, %s)
        """, (sales_item_id, formated_tag_id))

        # Step 5: Mark tag as REGISTERED
        print("tag id:" + str(tag["id"]))
        cursor.execute("""
            UPDATE tag_register
            SET registeredStatus = 'UN-REGISTERED'
            WHERE id = %s
        """, (tag["id"],))

        # Step 6: Check if all tags are assigned for this item

        cursor.execute("""
            SELECT COUNT(*) as tag_count
            FROM salesItemTagRegister
            WHERE salesItemId = %s
        """, (sales_item_id,))

        result = cursor.fetchone()
        tag_count = result["tag_count"]

        # Get required quantity
        cursor.execute("""
            SELECT SIQuantity
            FROM salesItem
            WHERE SIID = %s
        """, (sales_item_id,))

        item_qty = cursor.fetchone()["SIQuantity"]

        # Unlock only if all tags are assigned
        if tag_count >= item_qty:
            cursor.execute("""
                UPDATE salesItem
                SET SIItemUnlockStatus = 1
                WHERE SIID = %s
            """, (sales_item_id,))

        # Step 6: Update bottle cap
        cursor.execute("""
            UPDATE bottlecap
            SET bCAllocationStatus = 'NOT ALLOCATED'
            WHERE bCTagId = %s
        """, (formated_tag_id,))

        connection.commit()

        return {
            "success": True,
            "message": "Tag assigned successfully",
            "data": {
                "billNo": bill_no,
                "tagId": tag_id,
                "salesItemId": sales_item_id,
                "productId": product_id,
                "productName": item["SIPName"]
            }
        }

    except Exception as e:
        if connection:
            connection.rollback()
        return {
            "success": False,
            "message": str(e)
        }

    finally:
        try:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
        except:
            pass