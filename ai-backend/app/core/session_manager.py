import json
import logging
import redis

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class RedisSessionManager:
    def __init__(self, host='127.0.0.1', port=6379, db=0, socket_timeout=0.5):
        self.host = host
        self.port = port
        self.db = db
        self.socket_timeout = socket_timeout
        self.use_redis = False
        self.memory_store = {}
        self.connect()

    def connect(self):
        try:
            self.client = redis.Redis(
                host=self.host,
                port=self.port,
                db=self.db,
                socket_timeout=self.socket_timeout,
                socket_connect_timeout=0.3,
                decode_responses=True
            )
            # Ping to verify active connection
            self.client.ping()
            self.use_redis = True
            logging.info("Successfully connected to Redis session store.")
        except Exception as e:
            self.use_redis = False
            logging.warning(f"Redis not available. Falling back to in-memory session store. Reason: {e}")

    def get_session(self, user_id: str) -> dict:
        if self.use_redis:
            try:
                data = self.client.get(f"session:{user_id}")
                if data:
                    return json.loads(data)
            except Exception as e:
                logging.error(f"Redis get failed: {e}. Reconnecting/falling back to in-memory.")
                self.connect()
        
        # Fallback to local memory store
        if user_id not in self.memory_store:
            self.memory_store[user_id] = {"last_menu_item": None, "last_order_id": None, "loyalty_points": 0}
        else:
            if "loyalty_points" not in self.memory_store[user_id]:
                self.memory_store[user_id]["loyalty_points"] = 0
        return self.memory_store[user_id]
        
    def add_loyalty_points(self, user_id: str, points: int) -> int:
        session = self.get_session(user_id)
        current = session.get("loyalty_points", 0) + points
        session["loyalty_points"] = current
        self.save_session(user_id, session)
        return current

    def save_session(self, user_id: str, session_data: dict):
        if self.use_redis:
            try:
                self.client.set(f"session:{user_id}", json.dumps(session_data))
                return
            except Exception as e:
                logging.error(f"Redis set failed: {e}. Reconnecting/falling back to in-memory.")
                self.connect()
        
        self.memory_store[user_id] = session_data

    def clear_session(self, user_id: str):
        if self.use_redis:
            try:
                self.client.delete(f"session:{user_id}")
                return
            except Exception as e:
                logging.error(f"Redis delete failed: {e}.")
        
        if user_id in self.memory_store:
            del self.memory_store[user_id]
