#!/usr/bin/env python3
"""
Script to run RQ workers for background task processing
"""
import sys
import os
import argparse
import subprocess


def main():
    """Main function to run RQ workers"""
    parser = argparse.ArgumentParser(
        description='Run RQ workers for background task processing'
    )
    parser.add_argument(
        '--queues', 
        default='default', 
        help='Comma-separated list of queues to process'
    )
    parser.add_argument(
        '--workers', 
        type=int, 
        default=1, 
        help='Number of worker processes'
    )
    
    args = parser.parse_args()
    
    # Parse queue names
    queue_names = [q.strip() for q in args.queues.split(',')]
    
    print("🚀 Starting RQ workers for task processing...")
    print(f"   Queues: {', '.join(queue_names)}")
    print(f"   Workers: {args.workers}")
    
    # Check if RQ is installed
    try:
        __import__('rq')
        print("✅ RQ is installed")
    except ImportError:
        print("❌ RQ is not installed")
        print("   Please install RQ: pip install rq")
        return 1
    
    # Check if Redis is running
    try:
        redis_module = __import__('redis')
        redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379')
        redis_conn = redis_module.from_url(redis_url)
        redis_conn.ping()
        print("✅ Redis is running")
    except Exception as e:
        print(f"❌ Redis is not running or not accessible: {e}")
        print("   Please start Redis server first")
        return 1
    
    # Run RQ workers
    try:
        # Build the command
        cmd = [
            sys.executable, '-m', 'rq', 'worker',
            '--url', redis_url,
            '--worker-class', 'rq.Worker',
        ]
        
        # Add queue names
        cmd.extend(queue_names)
        
        # Add worker count if more than 1
        if args.workers > 1:
            cmd.extend(['--workers', str(args.workers)])
            
        print("🔄 Starting RQ workers...")
        print("   Command:", ' '.join(cmd))
        
        # Run the workers
        subprocess.run(cmd, check=True)
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running RQ workers: {e}")
        return 1
    except KeyboardInterrupt:
        print("\n🛑 Workers stopped by user")
        return 0
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())