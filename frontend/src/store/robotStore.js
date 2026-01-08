import { create } from 'zustand';

const useRobotStore = create((set) => ({
  robots: {},
  alerts: [],
  connected: false,
  
  updateRobot: (robotName, data) => set((state) => ({
    robots: {
      ...state.robots,
      [robotName]: {
        ...state.robots[robotName],
        ...data,
        lastUpdate: Date.now()
      }
    }
  })),
  
  addAlert: (alert) => set((state) => ({
    alerts: [alert, ...state.alerts].slice(0, 50) // Keep last 50 alerts
  })),
  
  setConnected: (connected) => set({ connected }),
  
  clearRobots: () => set({ robots: {}, alerts: [] }),
}));

export default useRobotStore;
