#!/usr/bin/env python3
"""
Запуск воркера Spotify BotFarm
"""

import asyncio
import sys
import argparse
from spotify_bot import Worker

async def main():
    parser = argparse.ArgumentParser(description='Spotify BotFarm Worker')
    parser.add_argument('--id', help='Worker ID', default=None)
    parser.add_argument('--headless', action='store_true', help='Run in headless mode')
    parser.add_argument('--debug', action='store_true', help='Enable debug logging')
    
    args = parser.parse_args()
    
    if args.debug:
        import logging
        logging.getLogger().setLevel(logging.DEBUG)
    
    worker = Worker(args.id)
    
    try:
        await worker.run()
    except KeyboardInterrupt:
        print("\nWorker stopped by user")
    except Exception as e:
        print(f"Worker error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())