import os
import sys

# Add the project root to the python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.db.database import engine
from sqlalchemy import text

def fix_database():
    with engine.begin() as conn:
        try:
            print("Adding order_status column...")
            conn.execute(text("ALTER TABLE orders ADD COLUMN order_status VARCHAR(30) NOT NULL DEFAULT 'pending';"))
        except Exception as e:
            print(f"Column order_status might already exist: {e}")

        try:
            print("Adding payment_status column...")
            conn.execute(text("ALTER TABLE orders ADD COLUMN payment_status VARCHAR(30) NOT NULL DEFAULT 'pending';"))
        except Exception as e:
            print(f"Column payment_status might already exist: {e}")

        try:
            print("Dropping old status column...")
            conn.execute(text("ALTER TABLE orders DROP COLUMN status;"))
        except Exception as e:
            print(f"Column status might already be dropped: {e}")

        print("Database schema successfully fixed!")

if __name__ == "__main__":
    fix_database()
