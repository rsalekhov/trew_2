from sqlalchemy import create_engine, Column, Integer, String, BigInteger, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

Base = declarative_base()


class Driver(Base):
    __tablename__ = 'drivers'

    id = Column(Integer, primary_key=True)
    user_id = Column(BigInteger, nullable=False, unique=True)
    username = Column(String(100))
    start_point = Column(String(500), nullable=False)
    end_point = Column(String(500), nullable=False)
    status = Column(String(20), default='active')  # active, matched, inactive
    created_at = Column(DateTime, default=datetime.now)

    matches = relationship("Match", back_populates="driver")


class Passenger(Base):
    __tablename__ = 'passengers'

    id = Column(Integer, primary_key=True)
    user_id = Column(BigInteger, nullable=False, unique=True)
    username = Column(String(100))
    start_point = Column(String(500), nullable=False)
    end_point = Column(String(500), nullable=False)
    status = Column(String(20), default='active')  # active, matched, inactive
    created_at = Column(DateTime, default=datetime.now)

    matches = relationship("Match", back_populates="passenger")


class Match(Base):
    __tablename__ = 'matches'

    id = Column(Integer, primary_key=True)
    driver_id = Column(Integer, ForeignKey('drivers.id'))
    passenger_id = Column(Integer, ForeignKey('passengers.id'))
    status = Column(String(20), default='proposed')  # proposed, accepted, canceled, completed
    created_at = Column(DateTime, default=datetime.now)

    driver = relationship("Driver", back_populates="matches")
    passenger = relationship("Passenger", back_populates="matches")