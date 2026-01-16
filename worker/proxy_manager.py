import random
import aiohttp
from typing import List, Optional


class ProxyManager:
    def __init__(self, proxies: List[str] = None):
        self.proxies = proxies or []
        self.valid_proxies = []
        
    async def check_proxy(self, proxy: str) -> bool:
        """Проверка работоспособности прокси"""
        try:
            connector = aiohttp.TCPConnector(ssl=False)
            timeout = aiohttp.ClientTimeout(total=10)
            
            async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
                async with session.get(
                    'http://httpbin.org/ip',
                    proxy=proxy,
                    headers={'User-Agent': 'Mozilla/5.0'}
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        print(f"Прокси {proxy} работает, IP: {data.get('origin')}")
                        return True
        except Exception as e:
            print(f"Прокси {proxy} не работает: {str(e)}")
        return False
    
    async def validate_all(self):
        """Проверка всех прокси"""
        valid = []
        for proxy in self.proxies:
            if await self.check_proxy(proxy):
                valid.append(proxy)
        self.valid_proxies = valid
        return valid
    
    def get_random_proxy(self) -> Optional[str]:
        """Получить случайный рабочий прокси"""
        if not self.valid_proxies:
            return None
        return random.choice(self.valid_proxies)
    
    def remove_proxy(self, proxy: str):
        """Удалить нерабочий прокси"""
        if proxy in self.valid_proxies:
            self.valid_proxies.remove(proxy)
        if proxy in self.proxies:
            self.proxies.remove(proxy)