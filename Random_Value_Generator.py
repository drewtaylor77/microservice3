# -*- coding: utf-8 -*-
import random
import zmq
import logging

# === Configuration Constants ===
PORT = 5555
DEFAULT_RANGE = (1, 100)
SHUTDOWN_CMD = "Q"

# === Setup Logging ===
logging.basicConfig(level=logging.INFO)

def handle_message(request):
    """
    Handle a single incoming request and return a structured JSON response.
    Responsibilities:
    - Validate request format
    - Generate random numbers or choices
    - Handle shutdown command
    """
    if not request:
        return {"error": "Request must have content"}

    if request[0] == SHUTDOWN_CMD:
        return {"status": "Shutting Down"}

    if len(request) == 1:
        return {"result": random.uniform(*DEFAULT_RANGE)}

    if (
        len(request) == 2
        and all(isinstance(x, (int, float)) for x in request)
        and request[0] < request[1]
    ):
        return {"result": random.uniform(request[0], request[1])}

    try:
        return {"result": random.choice(request)}
    except (IndexError, TypeError):
        return {"error": "Invalid request format"}

def main():
    """Start the ZeroMQ server and process incoming requests."""
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.bind(f"tcp://localhost:{PORT}")
    logging.info(f"Server started on port {PORT}")

    while True:
        try:
            request = socket.recv_json()
            response = handle_message(request)
            socket.send_json(response)

            if response.get("status") == "Shutting Down":
                break
        except ValueError as e:
            logging.error(f"JSON error: {e}")
            socket.send_json({"error": "Invalid JSON"})

if __name__ == "__main__":
    main()