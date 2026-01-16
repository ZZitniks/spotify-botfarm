#!/usr/bin/env python3
"""
Тестовый запуск бота Spotify
"""

import asyncio
import json
from worker.spotify_bot import SpotifyBot

async def test_single_bot():
    """Тест одного бота"""
    print("🧪 Starting Spotify Bot test...")
    
    test_account = {
        "email": "YOUR_SPOTIFY_EMAIL",
        "password": "YOUR_SPOTIFY_PASSWORD",
        "username": "test_user"
    }
    
    proxy = None  # "http://user:pass@proxy:port"
    
    print(f"🔧 Account: {test_account['email']}")
    print(f"🔌 Proxy: {proxy if proxy else 'No proxy'}")
    
    bot = SpotifyBot(
        worker_id="test_bot_1",
        account=test_account,
        proxy=proxy,
        headless=False 
    )
    
    try:
        track_url = "https://open.spotify.com/track/7qiZfU4dY1lWllzX7mPBI3"
        
        print(f"🎵 Testing track: {track_url}")
        
        result = await bot.run_task({
            "id": "test_1",
            "track_url": track_url,
            "task_type": "listen",
            "duration_seconds": 30  
        })
        
        print("\n📊 Test Results:")
        print(json.dumps(result, indent=2, default=str))
        
        if result.get("success"):
            print("\n✅ Test PASSED!")
        else:
            print("\n❌ Test FAILED!")
            if result.get("details", {}).get("error"):
                print(f"Error: {result['details']['error']}")
    
    except Exception as e:
        print(f"\n💥 Test ERROR: {str(e)}")
    
    finally:
        await bot.close()

if __name__ == "__main__":
    print("⚠️  WARNING: This test will use real Spotify account!")
    print("Make sure you have updated the email/password in run_test.py")
    print("Press Ctrl+C to cancel or wait 5 seconds to continue...")
    
    try:
        asyncio.run(test_single_bot())
    except KeyboardInterrupt:
        print("\n❌ Test cancelled by user")