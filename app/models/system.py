from app import db
from datetime import datetime

class Batch(db.Model):
    """Batch model - represents divisions of employees"""
    __tablename__ = 'batches'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)  # Batch 1, Batch 2
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Batch {self.name}>'

class Squad(db.Model):
    """Squad model - represents teams within batches"""
    __tablename__ = 'squads'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)  # Squad 1, Squad 2, etc
    batch_id = db.Column(db.Integer, db.ForeignKey('batches.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    batch = db.relationship('Batch', backref='squads')
    
    def __repr__(self):
        return f'<Squad {self.name}>'

def initialize_system():
    """Initialize batches and squads"""
    # Check if already initialized
    if Batch.query.first() is not None:
        return
    
    # Create batches
    batch1 = Batch(name='Batch 1')
    batch2 = Batch(name='Batch 2')
    db.session.add(batch1)
    db.session.add(batch2)
    db.session.commit()
    
    # Create squads
    # Batch 1: Squads 1-5
    for i in range(1, 6):
        squad = Squad(name=f'Squad {i}', batch_id=batch1.id)
        db.session.add(squad)
    
    # Batch 2: Squads 6-10
    for i in range(6, 11):
        squad = Squad(name=f'Squad {i}', batch_id=batch2.id)
        db.session.add(squad)
    
    db.session.commit()
