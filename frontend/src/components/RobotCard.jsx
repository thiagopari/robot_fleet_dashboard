import React from 'react';
import { Battery, MapPin, Wifi, WifiOff, Activity } from 'lucide-react';

const RobotCard = ({ robotName, robotData }) => {
  if (!robotData) {
    return (
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold">{robotName}</h3>
          <WifiOff className="text-red-500" size={20} />
        </div>
        <p className="text-gray-400">No data available</p>
      </div>
    );
  }
  
  const { position, battery, connected, lastUpdate } = robotData;
  
  // Calculate time since last update
  const timeSinceUpdate = lastUpdate ? Math.floor((Date.now() - lastUpdate) / 1000) : null;
  
  // Battery color
  const getBatteryColor = (percentage) => {
    if (!percentage) return 'text-gray-500';
    if (percentage > 50) return 'text-green-500';
    if (percentage > 20) return 'text-yellow-500';
    return 'text-red-500';
  };
  
  // Connection status
  const connectionStatus = connected && timeSinceUpdate < 10;
  
  return (
    <div className="bg-gray-800 rounded-lg p-6 border border-gray-700 hover:border-blue-500 transition-colors">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold capitalize">{robotName}</h3>
        {connectionStatus ? (
          <Wifi className="text-green-500" size={20} />
        ) : (
          <WifiOff className="text-red-500" size={20} />
        )}
      </div>
      
      {/* Status indicators */}
      <div className="space-y-3">
        {/* Position */}
        {position && (
          <div className="flex items-center space-x-2">
            <MapPin className="text-blue-400" size={18} />
            <span className="text-sm">
              Position: ({position.x?.toFixed(2) || '0.00'}, {position.y?.toFixed(2) || '0.00'})
            </span>
          </div>
        )}
        
        {/* Battery */}
        {battery && (
          <div className="flex items-center space-x-2">
            <Battery className={getBatteryColor(battery.percentage)} size={18} />
            <span className="text-sm">
              Battery: {battery.percentage?.toFixed(1) || '0'}%
            </span>
            {battery.voltage && (
              <span className="text-xs text-gray-400 ml-2">
                ({battery.voltage.toFixed(2)}V)
              </span>
            )}
          </div>
        )}
        
        {/* Activity status */}
        <div className="flex items-center space-x-2">
          <Activity className="text-purple-400" size={18} />
          <span className="text-sm">
            {connectionStatus ? (
              <span className="text-green-500">Active</span>
            ) : (
              <span className="text-gray-400">
                Last seen: {timeSinceUpdate ? `${timeSinceUpdate}s ago` : 'Never'}
              </span>
            )}
          </span>
        </div>
      </div>
      
      {/* Status badge */}
      <div className="mt-4 pt-4 border-t border-gray-700">
        <div className="flex items-center justify-between">
          <span className="text-xs text-gray-400">Status</span>
          <span className={`text-xs px-2 py-1 rounded ${
            connectionStatus ? 'bg-green-500/20 text-green-500' : 'bg-red-500/20 text-red-500'
          }`}>
            {connectionStatus ? 'ONLINE' : 'OFFLINE'}
          </span>
        </div>
      </div>
    </div>
  );
};

export default RobotCard;
