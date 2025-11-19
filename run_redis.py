#!/usr/bin/env python3
"""
Script to run Redis server for task queue
"""
import sys
import subprocess
import time


def main():
    """Main function to run Redis server"""
    print("🚀 Starting Redis server for task queue...")
    
    # Check if Redis is installed
    try:
        subprocess.run(
            ['redis-server', '--version'], 
            check=True, 
            capture_output=True
        )
        print("✅ Redis is installed")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Redis is not installed or not in PATH")
        print("   Please install Redis:")
        print(
            "   - Windows: https://github.com/microsoftarchive/redis/releases"
        )
        print("   - macOS: brew install redis")
        print("   - Linux: sudo apt-get install redis-server")
        return 1
    
    # Start Redis server
    try:
        # Start Redis in the background
        redis_process = subprocess.Popen(
            ['redis-server'], 
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        
        # Give Redis time to start
        time.sleep(2)
        
        # Check if Redis is running
        try:
            subprocess.run(
                ['redis-cli', 'ping'], 
                check=True, 
                capture_output=True, 
                text=True
            )
            print("✅ Redis server is running")
            print("   PID:", redis_process.pid)
            print("   Press Ctrl+C to stop")
            
            # Keep the script running
            try:
                redis_process.wait()
            except KeyboardInterrupt:
                print("\n🛑 Stopping Redis server...")
                redis_process.terminate()
                redis_process.wait()
                print("✅ Redis server stopped")
                
        except subprocess.CalledProcessError:
            print("❌ Failed to connect to Redis server")
            redis_process.terminate()
            return 1
            
    except Exception as e:
        print(f"❌ Error starting Redis: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())