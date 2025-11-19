#!/usr/bin/env python3
"""
Script to run the FastAPI application
"""
import os
import sys
import subprocess
import argparse


def main():
    """Main function to run the FastAPI application"""
    desc = 'Run Medical AI System FastAPI app'
    parser = argparse.ArgumentParser(description=desc)
    
    parser.add_argument(
        '--host', 
        default='0.0.0.0', 
        help='Host to bind to'
    )
    
    parser.add_argument(
        '--port', 
        type=int, 
        default=5000, 
        help='Port to bind to'
    )
    
    parser.add_argument(
        '--reload', 
        action='store_true', 
        help='Enable auto-reload'
    )
    
    parser.add_argument(
        '--workers', 
        type=int, 
        default=1, 
        help='Number of workers'
    )
    
    args = parser.parse_args()
    
    # Check if required environment variables are set
    env_vars = [
        'VITE_API_URL', 
        'VITE_SUPABASE_URL', 
        'VITE_SUPABASE_ANON_KEY'
    ]
    missing_vars = [var for var in env_vars if not os.getenv(var)]
    
    if missing_vars:
        print("⚠️  Warning: Missing environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("   Using defaults from .env.example\n")
    
    # Run the FastAPI application
    try:
        cmd = [
            sys.executable, '-m', 'uvicorn',
            'backend.fastapi_main:app',
            '--host', args.host,
            '--port', str(args.port),
        ]
        
        if args.reload:
            cmd.append('--reload')
            
        if args.workers > 1:
            cmd.extend(['--workers', str(args.workers)])
            
        print(f"🚀 Starting FastAPI server on {args.host}:{args.port}")
        if args.reload:
            print("🔄 Auto-reload enabled")
        if args.workers > 1:
            print(f"👥 {args.workers} workers")
            
        subprocess.run(cmd, check=True)
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running FastAPI application: {e}")
        return 1
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
        return 0
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())