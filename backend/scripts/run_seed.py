import os
import sys

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Run the seed script
os.chdir(os.path.dirname(os.path.abspath(__file__)))
exec(open('seed_sms_lucknow.py', encoding='utf-8').read())
