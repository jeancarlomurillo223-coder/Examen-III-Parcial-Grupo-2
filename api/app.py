import os
import socket
from flask import Flask, jsonify
import redis

app = Flask(__name__)

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=int(os.getenv("REDIS_PORT", "6379")),
    password=os.environ["REDIS_PASSWORD"],
    decode_responses=True,
    socket_connect_timeout=3,
    socket_timeout=3,
)

@app.get("/")
def index():
    visits = redis_client.incr("visitas")
    return jsonify(hostname=socket.gethostname(), visitas=visits)

@app.get("/health")
def health():
    try:
        redis_client.ping()
        return jsonify(status="healthy"), 200
    except redis.RedisError:
        return jsonify(status="unhealthy"), 503

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
