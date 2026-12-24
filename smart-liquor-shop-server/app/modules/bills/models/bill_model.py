from app.extensions import db

class Bill(db.Model):
    __tablename__ = "bill"
    __table_args__ = {"extend_existing": True}

    BNo = db.Column("BNo", db.String(50), primary_key=True)
    BCashierID = db.Column("BCashierID", db.Integer)
    BDate = db.Column("BDate", db.Date)       # DATE is fine
    BTime = db.Column("BTime", db.String(20)) # VARCHAR
    BClearance = db.Column("BClearance", db.String(20))
