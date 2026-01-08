import React, { useRef } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Grid, Text, Box } from '@react-three/drei';
import useRobotStore from '../store/robotStore';

// Individual robot marker in 3D space
const RobotMarker = ({ position, name, color, connected }) => {
  const meshRef = useRef();
  
  // Animate robot (gentle pulsing when active)
  useFrame((state) => {
    if (meshRef.current && connected) {
      meshRef.current.scale.y = 1 + Math.sin(state.clock.elapsedTime * 2) * 0.1;
    }
  });
  
  if (!position) return null;
  
  return (
    <group position={[position.x, 0, position.y]}>
      {/* Robot body */}
      <mesh ref={meshRef} position={[0, 0.3, 0]}>
        <boxGeometry args={[0.4, 0.4, 0.4]} />
        <meshStandardMaterial 
          color={connected ? color : '#666666'} 
          emissive={connected ? color : '#000000'}
          emissiveIntensity={0.2}
        />
      </mesh>
      
      {/* Direction indicator (cone pointing forward) */}
      <mesh position={[0, 0.3, 0.3]} rotation={[Math.PI / 2, 0, 0]}>
        <coneGeometry args={[0.15, 0.25, 4]} />
        <meshStandardMaterial color={connected ? color : '#666666'} />
      </mesh>
      
      {/* Robot label */}
      <Text
        position={[0, 0.9, 0]}
        fontSize={0.25}
        color="white"
        anchorX="center"
        anchorY="middle"
        outlineWidth={0.02}
        outlineColor="#000000"
      >
        {name}
      </Text>
      
      {/* Ground shadow circle */}
      <mesh position={[0, 0.01, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[0.5, 32]} />
        <meshBasicMaterial color="black" opacity={0.3} transparent />
      </mesh>
      
      {/* Connection status indicator (small sphere above robot) */}
      {connected && (
        <mesh position={[0, 0.8, 0]}>
          <sphereGeometry args={[0.08, 16, 16]} />
          <meshBasicMaterial color="#10b981" />
        </mesh>
      )}
    </group>
  );
};

// Main 3D scene
const Scene = () => {
  const { robots } = useRobotStore();
  
  // Color map for robots
  const robotColors = {
    robot1: '#3b82f6', // blue
    robot2: '#10b981', // green
    robot3: '#f59e0b', // yellow
    robofox: '#8b5cf6', // purple
    balloonboy: '#ef4444', // red
  };
  
  return (
    <>
      {/* Lighting setup */}
      <ambientLight intensity={0.6} />
      <pointLight position={[10, 10, 10]} intensity={0.8} />
      <pointLight position={[-10, 10, -10]} intensity={0.4} />
      <pointLight position={[0, 5, 0]} intensity={0.3} color="#ffffff" />
      
      {/* Ground grid */}
      <Grid
        args={[30, 30]}
        cellSize={1}
        cellThickness={0.6}
        cellColor="#4b5563"
        sectionSize={5}
        sectionThickness={1.2}
        sectionColor="#6b7280"
        fadeDistance={40}
        fadeStrength={1}
        followCamera={false}
        infiniteGrid={false}
      />
      
      {/* Warehouse floor */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.01, 0]} receiveShadow>
        <planeGeometry args={[30, 30]} />
        <meshStandardMaterial 
          color="#1f2937" 
          roughness={0.8}
          metalness={0.2}
        />
      </mesh>
      
      {/* Boundary walls (optional visual guides) */}
      <Box args={[0.2, 0.5, 30]} position={[-15, 0.25, 0]}>
        <meshStandardMaterial color="#374151" transparent opacity={0.3} />
      </Box>
      <Box args={[0.2, 0.5, 30]} position={[15, 0.25, 0]}>
        <meshStandardMaterial color="#374151" transparent opacity={0.3} />
      </Box>
      <Box args={[30, 0.5, 0.2]} position={[0, 0.25, -15]}>
        <meshStandardMaterial color="#374151" transparent opacity={0.3} />
      </Box>
      <Box args={[30, 0.5, 0.2]} position={[0, 0.25, 15]}>
        <meshStandardMaterial color="#374151" transparent opacity={0.3} />
      </Box>
      
      {/* Robots */}
      {Object.entries(robots).map(([name, data]) => (
        <RobotMarker
          key={name}
          name={name}
          position={data.position}
          color={robotColors[name] || '#ffffff'}
          connected={data.connected}
        />
      ))}
      
      {/* Camera controls */}
      <OrbitControls
        enablePan={true}
        enableZoom={true}
        enableRotate={true}
        minDistance={5}
        maxDistance={40}
        maxPolarAngle={Math.PI / 2.2}
        target={[0, 0, 0]}
      />
    </>
  );
};

// Main component
const RobotMap3D = () => {
  const { robots } = useRobotStore();
  const robotCount = Object.keys(robots).length;
  
  return (
    <div className="bg-gray-800 rounded-lg border border-gray-700 overflow-hidden" style={{ height: '600px' }}>
      <div className="p-4 border-b border-gray-700">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold">3D Fleet Map</h2>
            <p className="text-sm text-gray-400 mt-1">
              {robotCount} robot{robotCount !== 1 ? 's' : ''} in view
            </p>
          </div>
          <div className="text-xs text-gray-400 space-y-1">
            <div>🖱️ Left click + drag: Rotate</div>
            <div>🖱️ Right click + drag: Pan</div>
            <div>🖱️ Scroll: Zoom</div>
          </div>
        </div>
      </div>
      
      <div style={{ height: 'calc(100% - 88px)', background: '#0f172a' }}>
        <Canvas
          camera={{ position: [15, 12, 15], fov: 50 }}
          shadows
        >
          <Scene />
        </Canvas>
      </div>
    </div>
  );
};

export default RobotMap3D;
