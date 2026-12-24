from app.extensions import db

class SalesItem(db.Model):
    __tablename__ = "salesItem"
    __table_args__ = {"extend_existing": True}

    SIID = db.Column("SIID", db.Integer, primary_key=True)
    SIPID = db.Column("SIPID", db.Integer)
    SIPName = db.Column("SIPName", db.String(100))
    SIWeight = db.Column("SIWeight", db.String(50))        # <-- changed
    SIQuantity = db.Column("SIQuantity", db.Integer)
    SIUnitPrice = db.Column("SIUnitPrice", db.String(50))  # <-- changed
    SITotalAmount = db.Column("SITotalAmount", db.String(50)) # <-- changed
    SIBNo = db.Column("SIBNo", db.String(50))  # links to BNo
    SIType = db.Column("SIType", db.String(50))
    SIItemUnlockStatus = db.Column("SIItemUnlockStatus", db.String(20))