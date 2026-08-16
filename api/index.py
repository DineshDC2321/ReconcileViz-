import os
import sys

# Ensure backend package is resolvable in Vercel's environment
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.app import app

# Vercel serverless functions expect an exposed app object
# No app.run() is needed here because Vercel manages the WSGI server.
