import { useEffect, useRef } from 'react';
import useRobotStore from '../store/robotStore';

const WS_URL = 'ws://localhost:8000/ws';
const RECONNECT_DELAY = 3000;

export const useWebSocket = () => {
  const ws = useRef(null);
  const reconnectTimeout = useRef(null);
  
  const { updateRobot, addAlert, setConnected } = useRobotStore();
  
  const connect = () => {
    try {
      ws.current = new WebSocket(WS_URL);
      
      ws.current.onopen = () => {
        console.log('✅ WebSocket connected');
        setConnected(true);
        
        // Clear any pending reconnect
        if (reconnectTimeout.current) {
          clearTimeout(reconnectTimeout.current);
          reconnectTimeout.current = null;
        }
      };
      
      ws.current.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          
          if (message.type === 'initial_status') {
            // Handle initial robot status
            Object.entries(message.data).forEach(([robotName, robotData]) => {
              updateRobot(robotName, robotData);
            });
          } else {
            // Handle real-time updates
            const { robot_name, data_type } = message;
            
            if (data_type === 'position') {
              updateRobot(robot_name, {
                position: {
                  x: message.x,
                  y: message.y,
                  z: message.z,
                  orientation: message.orientation
                },
                velocity: {
                  linear: message.linear_velocity,
                  angular: message.angular_velocity
                }
              });
            } else if (data_type === 'battery') {
              updateRobot(robot_name, {
                battery: {
                  percentage: message.percentage,
                  voltage: message.voltage,
                  current: message.current
                }
              });
            } else if (data_type === 'alert') {
              addAlert({
                robotName: robot_name,
                type: message.alert_type,
                severity: message.severity,
                message: message.message,
                timestamp: message.timestamp
              });
            } else if (data_type === 'connection') {
              updateRobot(robot_name, {
                connected: message.connected
              });
            }
          }
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };
      
      ws.current.onerror = (error) => {
        console.error('❌ WebSocket error:', error);
      };
      
      ws.current.onclose = () => {
        console.log('🔌 WebSocket disconnected');
        setConnected(false);
        
        // Attempt reconnect
        reconnectTimeout.current = setTimeout(() => {
          console.log('🔄 Attempting to reconnect...');
          connect();
        }, RECONNECT_DELAY);
      };
    } catch (error) {
      console.error('Error creating WebSocket:', error);
      setConnected(false);
    }
  };
  
  useEffect(() => {
    connect();
    
    return () => {
      if (reconnectTimeout.current) {
        clearTimeout(reconnectTimeout.current);
      }
      if (ws.current) {
        ws.current.close();
      }
    };
  }, []);
  
  return ws.current;
};
