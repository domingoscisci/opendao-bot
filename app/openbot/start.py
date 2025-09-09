#!/usr/bin/env python3
"""
Startup script for OpenBot with plotting functionality.
This script will start both the Agno playground and the plot server.
"""

import subprocess
import sys
import time


def start_api_server():
    """Start the API server in the background."""
    print("🚀 Starting API server on http://127.0.0.1:8000...")
    try:
        # Start the API server
        process = subprocess.Popen(
            [sys.executable, "api_server.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        # Give it a moment to start
        time.sleep(2)

        # Check if it's still running
        if process.poll() is None:
            print("✅ API server started successfully!")
            print("📊 Available endpoints:")
            print("   - http://127.0.0.1:8000/ (server info)")
            print("   - http://127.0.0.1:8000/query (query data)")
            return process
        else:
            stdout, stderr = process.communicate()
            print("❌ API server failed to start:")
            print(f"STDOUT: {stdout.decode()}")
            print(f"STDERR: {stderr.decode()}")
            return None

    except Exception as e:
        print(f"❌ Error starting API server: {e}")
        return None


def start_plot_server():
    """Start the plot server in the background."""
    print("\n🚀 Starting plot server on http://127.0.0.1:8001...")
    try:
        # Start the plot server
        process = subprocess.Popen(
            [sys.executable, "plot_server.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        # Give it a moment to start
        time.sleep(2)

        # Check if it's still running
        if process.poll() is None:
            print("✅ Plot server started successfully!")
            print("📊 Available endpoints:")
            print("   - http://127.0.0.1:8001/ (server info)")
            print("   - http://127.0.0.1:8001/plots/list (list plots)")
            print("   - http://127.0.0.1:8001/plot/{filename} (view plot)")
            return process
        else:
            stdout, stderr = process.communicate()
            print("❌ Plot server failed to start:")
            print(f"STDOUT: {stdout.decode()}")
            print(f"STDERR: {stderr.decode()}")
            return None

    except Exception as e:
        print(f"❌ Error starting plot server: {e}")
        return None


def start_playground():
    """Start the Agno playground."""
    print("\n🎮 Starting Agno playground...")
    try:
        # Start the playground
        subprocess.run([sys.executable, "playground.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Playground failed: {e}")
    except KeyboardInterrupt:
        print("\n👋 Playground stopped by user")


def main():
    """Main startup function."""
    print("🤖 OpenBot Startup Script")
    print("=" * 50)

    # Start API server
    api_server = start_api_server()
    if not api_server:
        print("❌ Cannot start playground without API server")
        sys.exit(1)

    # Start plot server
    plot_server = start_plot_server()

    if plot_server:
        try:
            # Start playground (this will block)
            start_playground()
        finally:
            # Clean up plot server
            print("\n🧹 Cleaning up...")
            if plot_server.poll() is None:
                plot_server.terminate()
                plot_server.wait()
                print("✅ Plot server stopped")
    else:
        print("❌ Cannot start playground without plot server")
        sys.exit(1)


if __name__ == "__main__":
    main()
