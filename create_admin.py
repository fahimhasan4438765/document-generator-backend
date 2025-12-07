#!/usr/bin/env python3
"""
Quick script to create an admin user for testing purposes.
You can change the credentials after creation via the API or database.
"""
import asyncio
import sys
import uuid
from getpass import getpass
from tortoise import Tortoise
from config import settings
from models import User, UserRole
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def create_admin():
    # Convert postgresql:// to postgres:// for Tortoise ORM compatibility
    db_url = settings.DATABASE_URL.replace("postgresql://", "postgres://", 1)
    await Tortoise.init(
        db_url=db_url,
        modules={'models': ['models']}
    )
    
    try:
        # Check if any users exist
        user_count = await User.all().count()
        
        if user_count > 0:
            print(f"Found {user_count} existing user(s).")
            response = input("Do you want to create another admin user? (y/N): ")
            if response.lower() != 'y':
                print("Skipping admin user creation.")
                return
        
        # Get admin credentials
        print("\n=== Create Admin User ===")
        admin_email = input("Enter admin email: ").strip()
        if not admin_email:
            print("Email is required!")
            return
        
        admin_password = getpass("Enter admin password: ")
        if not admin_password:
            print("Password is required!")
            return
        
        # Check if user already exists
        existing_user = await User.filter(email=admin_email).first()
        if existing_user:
            print(f"User with email {admin_email} already exists!")
            return
        
        # Create admin user
        admin_user = await User.create(
            id=str(uuid.uuid4()),
            email=admin_email,
            password_hash=pwd_context.hash(admin_password),
            role=UserRole.ADMIN,
            is_active=True
        )
        
        print(f"\n✅ Admin user created successfully!")
        print(f"   Email: {admin_email}")
        print(f"   Role: ADMIN")
        print(f"   ID: {admin_user.id}")
        
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await Tortoise.close_connections()

if __name__ == "__main__":
    asyncio.run(create_admin())

