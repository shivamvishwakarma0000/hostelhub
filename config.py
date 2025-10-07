import os

class Config:
    SECRET_KEY = 'a-super-secret-key-you-should-change'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///../hostel.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False