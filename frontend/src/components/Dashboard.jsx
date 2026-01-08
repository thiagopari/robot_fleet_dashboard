import React from 'react';
import { useWebSocket } from '../hooks/useWebSocket';
import useRobotStore from '../store/robotStore';
import RobotCard from './RobotCard';
import AlertPanel from './AlertPanel';
import RobotMap3D from './RobotMap3D';
import { Wifi, WifiOff } from 'lucide-react';

const Dashboard = () => {
  useWebSocket(); // Establish WebSocket connection
  
  const { robots, alerts, connected } = useRobotStore();
  
  const robotList = Object.entries(robots);
  
  return (
    <div className="min-h-screen bg-gray-900 p-6">
      {/* Header */}
      <header className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-white mb-2">
              Robot Fleet Dashboard
            </h1>
            <p className="text-gray-400">
              Monitoring {robotList.length} robots
            </p>
          </div>
          
          <div className="flex items-center space-x-2">
            {connected ? (
              <>
                <Wifi className="text-green-500" size={24} />
                <span className="text-green-500 font-medium">Connected</span>
              </>
            ) : (
              <>
                <WifiOff className="text-red-500" size={24} />
                <span className="text-red-500 font-medium">Disconnected</span>
              </>
            )}
          </div>
        </div>
      </header>
      
      {/* Main content */}
      <div className="space-y-6">
        {/* 3D Map - Full width */}
        <RobotMap3D />
        
        {/* Robot cards and sidebar */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Robot cards - 2/3 width */}
          <div className="lg:col-span-2 space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {robotList.map(([robotName, robotData]) => (
                <RobotCard
                  key={robotName}
                  robotName={robotName}
                  robotData={robotData}
                />
              ))}
            </div>
            
            {robotList.length === 0 && (
              <div className="bg-gray-800 rounded-lg p-12 text-center border border-gray-700">
                <p className="text-gray-400 text-lg">
                  No robots detected. Make sure the simulator is running.
                </p>
                <p className="text-gray-500 text-sm mt-2">
                  Run: python3 fake_robot_simulator.py
                </p>
              </div>
            )}
          </div>
          
          {/* Sidebar - 1/3 width */}
          <div className="space-y-6">
            {/* Alert Panel */}
            <AlertPanel alerts={alerts} />
            
            {/* Stats Panel */}
            <div className="bg-gray-800 rounded-lg border border-gray-700 p-6">
              <h2 className="text-lg font-semibold mb-4">Fleet Statistics</h2>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-gray-400">Total Robots:</span>
                  <span className="text-white font-medium">{robotList.length}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-400">Active:</span>
                  <span className="text-green-500 font-medium">
                    {robotList.filter(([_, data]) => data.connected).length}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-400">Alerts:</span>
                  <span className="text-yellow-500 font-medium">{alerts.length}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
