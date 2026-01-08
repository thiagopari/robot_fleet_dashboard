from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
import json
from typing import List, Dict, Any
from datetime import datetime
import threading

# Try to import ROS2, but work without it if not available
try:
    import rclpy
    from rclpy.node import Node
    from nav_msgs.msg import Odometry
    from sensor_msgs.msg import BatteryState
    ROS2_AVAILABLE = True
except ImportError:
    ROS2_AVAILABLE = False
    print("WARNING: ROS2 not available. Running in mock mode.")

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"✅ Client connected. Total: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        print(f"❌ Client disconnected. Total: {len(self.active_connections)}")
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients"""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                disconnected.append(connection)
        
        for connection in disconnected:
            if connection in self.active_connections:
                self.active_connections.remove(connection)

# ROS2 Bridge Node
if ROS2_AVAILABLE:
    class ROS2Bridge(Node):
        """Bridge between ROS2 topics and web application"""
        
        def __init__(self, data_callback):
            super().__init__('fleet_dashboard_bridge')
            
            self.data_callback = data_callback
            self.robot_names = ['robot1', 'robot2', 'robot3']
            
            self.robot_data = {
                robot: {
                    'position': None,
                    'battery': None,
                    'last_update': None,
                    'connected': False
                } for robot in self.robot_names
            }
            
            # Create subscriptions
            self.odom_subscribers = {}
            self.battery_subscribers = {}
            
            for robot_name in self.robot_names:
                # Odometry
                self.odom_subscribers[robot_name] = self.create_subscription(
                    Odometry,
                    f'/{robot_name}/odom',
                    lambda msg, name=robot_name: self.odom_callback(msg, name),
                    10
                )
                
                # Battery
                self.battery_subscribers[robot_name] = self.create_subscription(
                    BatteryState,
                    f'/{robot_name}/battery_state',
                    lambda msg, name=robot_name: self.battery_callback(msg, name),
                    10
                )
            
            # Connection monitoring
            self.create_timer(5.0, self.check_connections)
            
            self.get_logger().info('🤖 ROS2 Bridge initialized')
        
        def odom_callback(self, msg: Odometry, robot_name: str):
            """Process odometry messages"""
            position_data = {
                'robot_name': robot_name,
                'data_type': 'position',
                'timestamp': datetime.utcnow().isoformat(),
                'x': msg.pose.pose.position.x,
                'y': msg.pose.pose.position.y,
                'z': msg.pose.pose.position.z,
                'orientation': {
                    'x': msg.pose.pose.orientation.x,
                    'y': msg.pose.pose.orientation.y,
                    'z': msg.pose.pose.orientation.z,
                    'w': msg.pose.pose.orientation.w
                },
                'linear_velocity': {
                    'x': msg.twist.twist.linear.x,
                    'y': msg.twist.twist.linear.y,
                    'z': msg.twist.twist.linear.z
                },
                'angular_velocity': {
                    'x': msg.twist.twist.angular.x,
                    'y': msg.twist.twist.angular.y,
                    'z': msg.twist.twist.angular.z
                }
            }
            
            self.robot_data[robot_name]['position'] = position_data
            self.robot_data[robot_name]['last_update'] = datetime.utcnow()
            self.robot_data[robot_name]['connected'] = True
            
            if self.data_callback:
                self.data_callback(robot_name, position_data)
        
        def battery_callback(self, msg: BatteryState, robot_name: str):
            """Process battery state messages"""
            battery_data = {
                'robot_name': robot_name,
                'data_type': 'battery',
                'timestamp': datetime.utcnow().isoformat(),
                'percentage': msg.percentage * 100 if msg.percentage <= 1.0 else msg.percentage,
                'voltage': msg.voltage,
                'current': msg.current
            }
            
            self.robot_data[robot_name]['battery'] = battery_data
            self.robot_data[robot_name]['last_update'] = datetime.utcnow()
            
            if self.data_callback:
                self.data_callback(robot_name, battery_data)
            
            # Low battery alert
            if battery_data['percentage'] < 20:
                alert_data = {
                    'robot_name': robot_name,
                    'data_type': 'alert',
                    'timestamp': datetime.utcnow().isoformat(),
                    'alert_type': 'low_battery',
                    'severity': 'warning' if battery_data['percentage'] > 10 else 'critical',
                    'message': f"Battery at {battery_data['percentage']:.1f}%"
                }
                if self.data_callback:
                    self.data_callback(robot_name, alert_data)
        
        def check_connections(self):
            """Check for disconnected robots"""
            now = datetime.utcnow()
            timeout_seconds = 10
            
            for robot_name, data in self.robot_data.items():
                if data['last_update']:
                    time_since_update = (now - data['last_update']).total_seconds()
                    
                    if time_since_update > timeout_seconds and data['connected']:
                        self.robot_data[robot_name]['connected'] = False
                        disconnect_data = {
                            'robot_name': robot_name,
                            'data_type': 'connection',
                            'timestamp': datetime.utcnow().isoformat(),
                            'connected': False,
                            'message': f'No data for {time_since_update:.0f}s'
                        }
                        if self.data_callback:
                            self.data_callback(robot_name, disconnect_data)
        
        def get_all_robots_status(self) -> Dict[str, Any]:
            """Get status of all robots"""
            return self.robot_data

# Global instances
manager = ConnectionManager()
ros2_bridge = None
ros2_thread = None

# Data callback
async def ros2_data_callback(robot_name: str, data: Dict[str, Any]):
    """Called by ROS2 bridge when new data arrives"""
    await manager.broadcast(data)

def ros2_callback_sync(robot_name: str, data: Dict[str, Any]):
    """Sync wrapper for async callback"""
    try:
        loop = asyncio.new_event_loop()
        loop.run_until_complete(ros2_data_callback(robot_name, data))
        loop.close()
    except:
        pass

def run_ros2_spin():
    """Run ROS2 spin in separate thread"""
    if ros2_bridge:
        rclpy.spin(ros2_bridge)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    global ros2_bridge, ros2_thread
    
    # Startup
    if ROS2_AVAILABLE:
        print("\n" + "="*60)
        print("🚀 Starting ROS2 Bridge...")
        print("="*60)
        
        try:
            rclpy.init()
            ros2_bridge = ROS2Bridge(data_callback=ros2_callback_sync)
            
            # Start ROS2 spin in background
            ros2_thread = threading.Thread(target=run_ros2_spin, daemon=True)
            ros2_thread.start()
            
            print("✅ ROS2 bridge started successfully")
            print("📡 Listening for robots on topics:")
            print("   - /robot1/odom, /robot1/battery_state")
            print("   - /robot2/odom, /robot2/battery_state")
            print("   - /robot3/odom, /robot3/battery_state")
            print("="*60 + "\n")
        except Exception as e:
            print(f"⚠️  Warning: Could not start ROS2 bridge: {e}")
            print("Running without ROS2 integration.\n")
    else:
        print("\n⚠️  ROS2 not available - running in API-only mode\n")
    
    yield
    
    # Shutdown
    if ROS2_AVAILABLE and ros2_bridge:
        print("\n🛑 Shutting down ROS2 bridge...")
        ros2_bridge.destroy_node()
        rclpy.shutdown()

# Create FastAPI app
app = FastAPI(title="Robot Fleet Dashboard API", lifespan=lifespan)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "message": "Robot Fleet Dashboard API",
        "version": "1.0.0",
        "status": "running",
        "ros2_available": ROS2_AVAILABLE
    }

@app.get("/api/robots")
async def get_robots():
    """Get list of all robots"""
    if ROS2_AVAILABLE and ros2_bridge:
        status = ros2_bridge.get_all_robots_status()
        return [
            {
                "name": name,
                "connected": data.get('connected', False),
                "last_update": data.get('last_update').isoformat() if data.get('last_update') else None
            }
            for name, data in status.items()
        ]
    else:
        # Mock data
        return [
            {"name": "robot1", "connected": False, "last_update": None},
            {"name": "robot2", "connected": False, "last_update": None},
            {"name": "robot3", "connected": False, "last_update": None}
        ]

@app.get("/api/status")
async def get_status():
    """Get system status"""
    return {
        "ros2_available": ROS2_AVAILABLE,
        "ros2_running": ros2_bridge is not None,
        "websocket_connections": len(manager.active_connections),
        "timestamp": datetime.utcnow().isoformat()
    }

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await manager.connect(websocket)
    
    try:
        # Send initial status
        if ROS2_AVAILABLE and ros2_bridge:
            initial_status = ros2_bridge.get_all_robots_status()
            
            # Convert datetime objects to strings for JSON serialization
            serializable_status = {}
            for robot_name, data in initial_status.items():
                serializable_status[robot_name] = {
                    'position': data.get('position'),
                    'battery': data.get('battery'),
                    'connected': data.get('connected', False),
                    'last_update': data.get('last_update').isoformat() if data.get('last_update') else None
                }
            
            await websocket.send_json({
                "type": "initial_status",
                "data": serializable_status
            })
        else:
            await websocket.send_json({
                "type": "connected",
                "message": "Connected (ROS2 not available)"
            })
        
        # Keep connection alive
        while True:
            data = await websocket.receive_text()
            # Handle client messages if needed
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)