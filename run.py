"""
Voice Pack API - Startup Script
Supports modifying the port via the PORT environment variable (default: 3201)
"""

import os

# Default port
DEFAULT_PORT = 3201


def main():
    # Get port from environment variable, otherwise use default
    port = int(os.getenv("PORT", str(DEFAULT_PORT)))

    print(f"🚀 Voice Pack API starting...")
    print(f"   📌 Port: {port}")
    print(f"   🌐 Web Admin: http://localhost:{port}/web")
    print(f"   📖 API Docs: http://localhost:{port}/docs")
    print(f"   🎵 API: http://localhost:{port}/api/voices")
    print()

    # Start with uvicorn
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=port,
        reload=True,
    )


if __name__ == "__main__":
    main()