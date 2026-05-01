"""
WebSocket Server - asyncio WebSocket server for IPC
Broadcasts state updates to Electron client and receives config updates
"""

import asyncio
import websockets
import json
import time


class GestureWebSocketServer:
    """
    WebSocket server for gesture recognition IPC
    
    Features:
    - Broadcasts gesture state to all connected clients (10 Hz default)
    - Receives configuration updates from clients
    - Non-blocking asyncio architecture
    """
    
    def __init__(self, port=8765, broadcast_hz=10):
        """
        Initialize WebSocket server
        
        Args:
            port (int): WebSocket port
            broadcast_hz (int): Broadcast frequency in Hz
        """
        self.port = port
        self.broadcast_hz = broadcast_hz
        self.broadcast_interval = 1.0 / broadcast_hz if broadcast_hz > 0 else 0.1
        
        # Connected clients
        self.clients = set()
        
        # Latest state to broadcast
        self.latest_state = {}
        
        # Configuration updates from clients
        self.config_updates = {}
        
        print(f"[WebSocket] Initialized on port {port} ({broadcast_hz} Hz)")
    
    async def handler(self, websocket, path):
        """
        Handle client connection
        
        Args:
            websocket: WebSocket connection
            path: Connection path
        """
        # Register client
        self.clients.add(websocket)
        client_id = id(websocket)
        print(f"[WebSocket] Client connected: {client_id} (total: {len(self.clients)})")
        
        try:
            # Listen for messages from client
            async for message in websocket:
                try:
                    data = json.loads(message)
                    
                    if data.get('type') == 'config_update':
                        # Store config updates
                        params = data.get('params', {})
                        self.config_updates.update(params)
                        print(f"[WebSocket] Config update from {client_id}: {params}")
                        
                        # Send acknowledgment
                        await websocket.send(json.dumps({
                            'type': 'config_ack',
                            'status': 'ok',
                            'updated': list(params.keys())
                        }))
                    
                    elif data.get('type') == 'ping':
                        # Respond to ping
                        await websocket.send(json.dumps({
                            'type': 'pong',
                            'ts': time.time()
                        }))
                
                except json.JSONDecodeError as e:
                    print(f"[WebSocket] Invalid JSON from {client_id}: {e}")
                except Exception as e:
                    print(f"[WebSocket] Error handling message from {client_id}: {e}")
        
        except websockets.exceptions.ConnectionClosed:
            pass
        
        finally:
            # Unregister client
            self.clients.remove(websocket)
            print(f"[WebSocket] Client disconnected: {client_id} (total: {len(self.clients)})")
    
    async def broadcast_state(self, state_data):
        """
        Broadcast state to all connected clients
        
        Args:
            state_data (dict): State data to broadcast
        """
        if not self.clients:
            return  # No clients connected
        
        # Store latest state
        self.latest_state = state_data
        
        # Add timestamp
        message_data = {
            'type': 'state_update',
            'ts': time.time(),
            **state_data
        }
        
        # Serialize to JSON
        try:
            message = json.dumps(message_data)
        except Exception as e:
            print(f"[WebSocket] Error serializing state: {e}")
            return
        
        # Send to all clients (gather handles failures gracefully)
        if self.clients:
            await asyncio.gather(
                *[client.send(message) for client in self.clients],
                return_exceptions=True
            )
    
    async def start_server(self):
        """Start WebSocket server (blocking)"""
        async with websockets.serve(self.handler, "localhost", self.port):
            print(f"[WebSocket] Server running on ws://localhost:{self.port}")
            await asyncio.Future()  # Run forever
    
    def get_config_updates(self):
        """
        Get and clear pending config updates
        
        Returns:
            dict: Configuration updates from clients
        """
        updates = self.config_updates.copy()
        self.config_updates.clear()
        return updates
    
    def has_clients(self):
        """Check if any clients are connected"""
        return len(self.clients) > 0


# Example usage (can be run standalone for testing)
if __name__ == "__main__":
    async def test_broadcast_loop(server):
        """Test: broadcast fake state every second"""
        counter = 0
        while True:
            await asyncio.sleep(1.0)
            counter += 1
            
            fake_state = {
                'state': 'POINTER_ACTIVE',
                'palm_center': {'x': 0.5, 'y': 0.5, 'z': 0.0},
                'palm_delta': 0.01 * counter,
                'action': 'left_click' if counter % 5 == 0 else None,
                'fps': 30.0
            }
            
            await server.broadcast_state(fake_state)
            print(f"[Test] Broadcast #{counter}: {fake_state['palm_delta']:.3f}")
    
    async def main_test():
        """Test main"""
        server = GestureWebSocketServer(port=8765, broadcast_hz=10)
        
        # Start server and broadcast loop concurrently
        await asyncio.gather(
            server.start_server(),
            test_broadcast_loop(server)
        )
    
    print("Starting WebSocket server test...")
    print("Connect with: wscat -c ws://localhost:8765")
    print("Press Ctrl+C to stop")
    
    try:
        asyncio.run(main_test())
    except KeyboardInterrupt:
        print("\nStopped")



