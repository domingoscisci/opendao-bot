#!/usr/bin/env python3
"""
Startup script for OpenBot with plotting functionality.
This script will start both the Agno playground and the plot server.
"""

import subprocess
import sys
import time


def cleanup_existing_processes():
    """Kill any existing processes on ports 8000 and 8001."""
    print("🧹 Cleaning up existing processes...")

    ports = [8000, 8001]
    for port in ports:
        # Fast method: Use lsof directly with timeout
        try:
            result = subprocess.run(
                ["lsof", "-ti", f":{port}"],
                capture_output=True,
                text=True,
                timeout=2,  # 2 second timeout
            )
            if result.returncode == 0 and result.stdout.strip():
                pids = result.stdout.strip().split("\n")
                for pid in pids:
                    if pid.strip().isdigit():
                        try:
                            subprocess.run(
                                ["kill", "-9", pid.strip()],
                                check=True,
                                timeout=1,
                            )
                            print(
                                f"✅ Killed process {pid.strip()} on port {port}"
                            )
                        except (
                            subprocess.CalledProcessError,
                            subprocess.TimeoutExpired,
                        ):
                            print(f"⚠️ Could not kill process {pid.strip()}")
            else:
                print(f"✅ Port {port} is free")
        except (
            subprocess.CalledProcessError,
            FileNotFoundError,
            subprocess.TimeoutExpired,
        ):
            # Quick fallback: kill known Python server processes
            try:
                result = subprocess.run(
                    ["pgrep", "-f", "api_server.py|plot_server.py"],
                    capture_output=True,
                    text=True,
                    timeout=1,
                )
                if result.returncode == 0 and result.stdout.strip():
                    pids = result.stdout.strip().split("\n")
                    for pid in pids:
                        if pid.strip().isdigit():
                            try:
                                subprocess.run(
                                    ["kill", "-9", pid.strip()],
                                    check=True,
                                    timeout=1,
                                )
                                print(
                                    f"✅ Killed Python server process {pid.strip()}"
                                )
                            except (
                                subprocess.CalledProcessError,
                                subprocess.TimeoutExpired,
                            ):
                                pass
                else:
                    print(f"✅ Port {port} appears to be free")
            except (
                subprocess.CalledProcessError,
                FileNotFoundError,
                subprocess.TimeoutExpired,
            ):
                print(f"✅ Port {port} appears to be free")

    print("🧹 Cleanup completed\n")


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


def start_agent_os():
    """Start the Agno Agent OS."""
    print("\n🎮 Starting Agno Agent OS...")
    try:
        # Start the Agent OS
        subprocess.run([sys.executable, "agent_os.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Agent OS failed: {e}")
    except KeyboardInterrupt:
        print("\n👋 Agent OS stopped by user")


def main():
    """Main startup function."""
    print("🤖 OpenBot Startup Script")
    print("=" * 50)

    # Clean up any existing processes first
    cleanup_existing_processes()

    # Start API server
    api_server = start_api_server()
    if not api_server:
        print("❌ Cannot start playground without API server")
        sys.exit(1)

    # Start plot server
    plot_server = start_plot_server()

    if plot_server:
        try:
            # Start Agent OS (this will block)
            start_agent_os()
        finally:
            # Clean up plot server
            print("\n🧹 Cleaning up...")
            if plot_server.poll() is None:
                plot_server.terminate()
                plot_server.wait()
                print("✅ Plot server stopped")
    else:
        print("❌ Cannot start Agent OS without plot server")
        sys.exit(1)


if __name__ == "__main__":
    main()
