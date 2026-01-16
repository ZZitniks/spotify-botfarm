import asyncio
import json
import random
import logging
from datetime import datetime
from typing import Optional, Dict, List
import uuid

from playwright.async_api import async_playwright, Page, BrowserContext
import aiohttp
import redis

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class SpotifyBot:
    def __init__(
        self,
        worker_id: str,
        account: Dict,
        proxy: Optional[str] = None,
        headless: bool = True
    ):
        """
        Бот для работы с Spotify
        
        Args:
            worker_id: уникальный ID воркера
            account: словарь с данными аккаунта
            proxy: строка прокси (http://user:pass@host:port)
            headless: безголовый режим браузера
        """
        self.worker_id = worker_id
        self.account = account
        self.proxy = proxy
        self.headless = headless
        
        self.browser = None
        self.context = None
        self.page = None
        
        self.stats = {
            "sessions": 0,
            "successful": 0,
            "failed": 0,
            "total_listen_time": 0
        }
    
    async def setup_browser(self):
        """Настройка браузера с антидетект-параметрами"""
        playwright = await async_playwright().start()
        
        proxy_config = None
        if self.proxy:
            proxy_config = {
                "server": self.proxy,
                "username": self._extract_proxy_username(),
                "password": self._extract_proxy_password(),
            }
        

        self.browser = await playwright.chromium.launch(
            headless=self.headless,
            proxy=proxy_config,
            args=self._get_browser_args(),
            executable_path="/usr/bin/chromium-browser" 
        )
        
        self.context = await self._create_context(playwright, proxy_config)
        
    
        self.page = await self.context.new_page()
        

        await self._add_stealth_scripts()
        
        logger.info(f"[{self.worker_id}] Browser setup completed")
    
    def _extract_proxy_username(self) -> Optional[str]:
        """Извлечение имени пользователя из прокси"""
        if not self.proxy or '@' not in self.proxy:
            return None
        auth_part = self.proxy.split('://')[1].split('@')[0]
        return auth_part.split(':')[0]
    
    def _extract_proxy_password(self) -> Optional[str]:
        """Извлечение пароля из прокси"""
        if not self.proxy or '@' not in self.proxy:
            return None
        auth_part = self.proxy.split('://')[1].split('@')[0]
        return auth_part.split(':')[1] if ':' in auth_part else None
    
    def _get_browser_args(self) -> List[str]:
        """Аргументы для запуска браузера"""
        return [
            '--disable-blink-features=AutomationControlled',
            '--disable-dev-shm-usage',
            '--no-sandbox',
            '--disable-web-security',
            '--disable-features=IsolateOrigins,site-per-process',
            '--disable-site-isolation-trials',
            '--disable-gpu',
            '--disable-software-rasterizer',
            '--disable-background-timer-throttling',
            '--disable-backgrounding-occluded-windows',
            '--disable-renderer-backgrounding',
            '--disable-infobars',
            '--window-size=1920,1080',
            f'--user-agent={self._get_random_user_agent()}'
        ]
    
    def _get_random_user_agent(self) -> str:
        """Случайный User-Agent"""
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1'
        ]
        return random.choice(user_agents)
    
    async def _create_context(self, playwright, proxy_config) -> BrowserContext:
        """Создание контекста браузера с эмуляцией устройства"""
        devices = ['iPhone 12', 'Pixel 5', 'Galaxy S20']
        device_name = random.choice(devices)
        device = playwright.devices[device_name]
        
        return await self.browser.new_context(
            **device,
            proxy=proxy_config,
            locale='en-US',
            timezone_id='America/New_York',
            permissions=['notifications'],
            color_scheme='dark' if random.random() > 0.5 else 'light',
            has_touch=True
        )
    
    async def _add_stealth_scripts(self):
        """Добавление скриптов для обхода детекции"""
        await self.context.add_init_script("""
            // Удаляем webdriver property
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
            
            // Скрываем признаки автоматизации
            window.chrome = { runtime: {} };
            
            // Переопределяем languages
            Object.defineProperty(navigator, 'languages', {
                get: () => ['en-US', 'en']
            });
            
            // Переопределяем платформу
            Object.defineProperty(navigator, 'platform', {
                get: () => 'Win32'
            });
            
            // Переопределяем connection
            const connection = navigator.connection || navigator.mozConnection || navigator.webkitConnection;
            if (connection) {
                Object.defineProperty(connection, 'rtt', { get: () => 100 });
                Object.defineProperty(connection, 'downlink', { get: () => 5 });
                Object.defineProperty(connection, 'effectiveType', { get: () => '4g' });
            }
        """)
    
    async def human_like_delay(self, min_seconds: float = 0.5, max_seconds: float = 2.0):
        """Задержка, имитирующая поведение человека"""
        delay = random.uniform(min_seconds, max_seconds)
        await asyncio.sleep(delay)
    
    async def human_like_mouse_move(self, element=None):
        """Имитация движения мыши"""
        if element:
            box = await element.bounding_box()
            if box:
                await self.page.mouse.move(
                    box['x'] + box['width'] / 2,
                    box['y'] + box['height'] / 2,
                    steps=random.randint(10, 30)
                )
                await self.human_like_delay(0.1, 0.3)
    
    async def login(self) -> bool:
        """Логин в Spotify"""
        try:
            logger.info(f"[{self.worker_id}] Attempting login for {self.account['email']}")
            
            await self.page.goto(
                'https://accounts.spotify.com/en/login',
                timeout=60000,
                wait_until='networkidle'
            )
            
            await self.page.wait_for_selector('input#login-username', timeout=10000)
            await self.human_like_delay(1, 2)
            
            username_input = await self.page.query_selector('input#login-username')
            await self.human_like_mouse_move(username_input)
            await username_input.click()
            await self.human_like_delay(0.2, 0.5)
            
            email = self.account['email']
            for char in email:
                await username_input.type(char, delay=random.uniform(50, 150))
            await self.human_like_delay(0.5, 1)

            password_input = await self.page.query_selector('input#login-password')
            await self.human_like_mouse_move(password_input)
            await password_input.click()
            await self.human_like_delay(0.2, 0.5)
            
            password = self.account['password']
            for char in password:
                await password_input.type(char, delay=random.uniform(50, 200))
            await self.human_like_delay(0.5, 1)
            
            login_button = await self.page.query_selector('button#login-button')
            await self.human_like_mouse_move(login_button)
            await login_button.click()
            
            try:
                await self.page.wait_for_url(
                    '**://open.spotify.com/**',
                    timeout=15000,
                    wait_until='networkidle'
                )
            except:
                if await self.page.query_selector('div[data-testid="error-message"]'):
                    logger.error(f"[{self.worker_id}] Login error detected")
                    return False
            
            await self.human_like_delay(2, 4)
            current_url = self.page.url
            if 'open.spotify.com' in current_url:
                logger.info(f"[{self.worker_id}] Login successful")
                return True
            
            logger.warning(f"[{self.worker_id}] Login may have failed, URL: {current_url}")
            return False
            
        except Exception as e:
            logger.error(f"[{self.worker_id}] Login error: {str(e)}")
            try:
                await self.page.screenshot(path=f"error_login_{self.worker_id}.png")
            except:
                pass
            return False
    
    async def listen_track(self, track_url: str, duration_seconds: int = 180) -> Dict:
        """
        Прослушивание трека
        
        Returns:
            Dict с результатами прослушивания
        """
        result = {
            "success": False,
            "listened_seconds": 0,
            "actions": [],
            "error": None
        }
        
        try:
            logger.info(f"[{self.worker_id}] Starting to listen: {track_url}")
            
            await self.page.goto(track_url, timeout=60000, wait_until='networkidle')
            await self.human_like_delay(3, 5)
            
        
            play_button = await self.page.wait_for_selector(
                'button[data-testid="play-button"]',
                timeout=10000
            )
            
            
            await self.human_like_mouse_move(play_button)
            await play_button.click()
            result["actions"].append("play_started")
            logger.info(f"[{self.worker_id}] Play started")
            
      
            total_listen_time = 0
            check_interval = 10  
            
            while total_listen_time < duration_seconds:
                await asyncio.sleep(check_interval)
                total_listen_time += check_interval
                result["listened_seconds"] = total_listen_time
                
                action_probability = random.random()
                
                if action_probability < 0.15: 
                    action = random.choice(['scroll', 'pause', 'volume', 'like', 'next'])
                    
                    if action == 'scroll':
                        scroll_amount = random.randint(200, 800)
                        await self.page.mouse.wheel(0, scroll_amount)
                        result["actions"].append(f"scrolled_{scroll_amount}")
                        logger.debug(f"[{self.worker_id}] Scrolled")
                        
                    elif action == 'pause' and total_listen_time > 30:
                        pause_button = await self.page.query_selector(
                            'button[data-testid="control-button-playpause"]'
                        )
                        if pause_button:
                            await pause_button.click()
                            await self.human_like_delay(2, 5)
                            await pause_button.click()
                            result["actions"].append("paused_and_resumed")
                            logger.debug(f"[{self.worker_id}] Paused and resumed")
                    
                    elif action == 'like':
                        liked = await self.like_current_track()
                        if liked:
                            result["actions"].append("liked_track")
                    
                    elif action == 'next' and total_listen_time > 60:
                        next_button = await self.page.query_selector(
                            'button[data-testid="control-button-skip-forward"]'
                        )
                        if next_button:
                            await next_button.click()
                            result["actions"].append("skipped_to_next")
                            break 
                
                if total_listen_time % 30 == 0:
                    progress = await self.page.query_selector('div[data-testid="playback-position"]')
                    if progress:
                        result["actions"].append(f"progress_check_{total_listen_time}")
                
                logger.debug(f"[{self.worker_id}] Listened {total_listen_time}/{duration_seconds} seconds")
            
            result["success"] = True
            self.stats["total_listen_time"] += total_listen_time
            self.stats["successful"] += 1
            
            logger.info(f"[{self.worker_id}] Listening completed: {total_listen_time} seconds")
            
        except Exception as e:
            result["error"] = str(e)
            result["success"] = False
            self.stats["failed"] += 1
            logger.error(f"[{self.worker_id}] Listening error: {str(e)}")
            
            try:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                await self.page.screenshot(path=f"error_listen_{self.worker_id}_{timestamp}.png")
            except:
                pass
        
        self.stats["sessions"] += 1
        return result
    
    async def like_current_track(self) -> bool:
        """Лайк текущего трека"""
        try:
            like_button = await self.page.query_selector('button[data-testid="add-button"]')
            if like_button:
                aria_label = await like_button.get_attribute('aria-label')
                if aria_label and 'Save to Your Library' in aria_label:
                    await self.human_like_mouse_move(like_button)
                    await like_button.click()
                    await self.human_like_delay(1, 2)
                    logger.debug(f"[{self.worker_id}] Liked the track")
                    return True
            return False
        except Exception as e:
            logger.debug(f"[{self.worker_id}] Like failed: {str(e)}")
            return False
    
    async def run_task(self, task_data: Dict) -> Dict:
        """Выполнение задачи"""
        start_time = datetime.now()
        
        result = {
            "worker_id": self.worker_id,
            "account": self.account['email'],
            "task_id": task_data.get('id'),
            "start_time": start_time.isoformat(),
            "end_time": None,
            "success": False,
            "details": {}
        }
        
        try:
            await self.setup_browser()
            
            login_success = await self.login()
            if not login_success:
                result["details"]["error"] = "Login failed"
                return result
            
            await self.human_like_delay(2, 4)
            
            task_type = task_data.get('task_type', 'listen')
            
            if task_type == 'listen':
                track_url = task_data['track_url']
                duration = task_data.get('duration_seconds', 180)
                
                listen_result = await self.listen_track(track_url, duration)
                result["details"]["listen"] = listen_result
                result["success"] = listen_result["success"]
                
            elif task_type == 'like':
                pass
            
            await self.human_like_delay(5, 10)
            
        except Exception as e:
            result["details"]["error"] = str(e)
            result["success"] = False
            logger.error(f"[{self.worker_id}] Task execution error: {str(e)}")
        
        finally:
            if self.browser:
                await self.browser.close()
            
            end_time = datetime.now()
            result["end_time"] = end_time.isoformat()
            result["duration"] = (end_time - start_time).total_seconds()
            
            result["stats"] = self.stats.copy()
        
        return result
    
    async def close(self):
        """Закрытие браузера"""
        if self.browser:
            await self.browser.close()
            logger.info(f"[{self.worker_id}] Browser closed")


class Worker:
    """Основной класс воркера"""
    
    def __init__(self, worker_id: str = None):
        self.worker_id = worker_id or f"worker_{uuid.uuid4().hex[:8]}"
        self.redis = redis.Redis(host='localhost', port=6379, db=0)
        self.running = False
        
        # Очереди
        self.task_queue = "tasks:queue"
        self.result_queue = "tasks:results"
        self.worker_set = "active_workers"
        
        logger.info(f"[{self.worker_id}] Worker initialized")
    
    async def connect(self):
        """Подключение к оркестратору"""
        try:
            self.redis.sadd(self.worker_set, self.worker_id)
            logger.info(f"[{self.worker_id}] Registered with orchestrator")
            return True
        except Exception as e:
            logger.error(f"[{self.worker_id}] Connection error: {str(e)}")
            return False
    
    async def fetch_task(self) -> Optional[Dict]:
        """Получение задачи из очереди"""
        try:
            task_data = self.redis.lpop(self.task_queue)
            if task_data:
                return json.loads(task_data)
            return None
        except Exception as e:
            logger.error(f"[{self.worker_id}] Fetch task error: {str(e)}")
            return None
    
    async def execute_task(self, task_data: Dict) -> Dict:
        """Выполнение задачи"""
        test_account = {
            "email": "test@example.com",
            "password": "testpass123",
            "username": "test_user"
        }
        
        proxy = None 
        
        bot = SpotifyBot(
            worker_id=self.worker_id,
            account=test_account,
            proxy=proxy,
            headless=True
        )
        
        result = await bot.run_task(task_data)
        return result
    
    async def report_result(self, result: Dict):
        """Отправка результата выполнения"""
        try:
            self.redis.rpush(self.result_queue, json.dumps(result))
            logger.info(f"[{self.worker_id}] Result reported: {result.get('success')}")
        except Exception as e:
            logger.error(f"[{self.worker_id}] Report result error: {str(e)}")
    
    async def run(self):
        """Основной цикл воркера"""
        self.running = True
        
        if not await self.connect():
            return
        
        logger.info(f"[{self.worker_id}] Worker started")
        
        while self.running:
            try:
                task_data = await self.fetch_task()
                
                if task_data:
                    logger.info(f"[{self.worker_id}] Processing task: {task_data.get('id')}")
                    
                    result = await self.execute_task(task_data)
                    
                    await self.report_result(result)
                    
                    await asyncio.sleep(random.uniform(10, 30))
                else:
                    await asyncio.sleep(5)
                    
            except KeyboardInterrupt:
                logger.info(f"[{self.worker_id}] Shutdown signal received")
                self.running = False
                
            except Exception as e:
                logger.error(f"[{self.worker_id}] Worker error: {str(e)}")
                await asyncio.sleep(10)
        
        self.redis.srem(self.worker_set, self.worker_id)
        logger.info(f"[{self.worker_id}] Worker stopped")


async def main():
    """Запуск воркера"""
    import sys
    
    worker_id = sys.argv[1] if len(sys.argv) > 1 else None
    worker = Worker(worker_id)
    
    try:
        await worker.run()
    except KeyboardInterrupt:
        logger.info("Shutting down...")


if __name__ == "__main__":
    asyncio.run(main())