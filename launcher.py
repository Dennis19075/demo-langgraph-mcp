#!/usr/bin/env python3
"""
Multi-Service Launcher
======================

Launches both FastAPI backend and Streamlit frontend for Azure App Service.
Supports different modes: development, frontend-only, backend-only, or both.
"""

import os
import sys
import subprocess
import signal
import time
import threading
from typing import Optional


class ServiceLauncher:
    """Manages multiple services (FastAPI + Streamlit)"""
    
    def __init__(self):
        self.processes = []
        self.mode = os.getenv("LAUNCH_MODE", "both").lower()
        self.backend_port = int(os.getenv("BACKEND_PORT", "8000"))
        self.frontend_port = int(os.getenv("FRONTEND_PORT", "8501"))
        
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        print(f"\n🛑 Received signal {signum}, shutting down services...")
        self.stop_all_services()
        sys.exit(0)
    
    def start_backend(self) -> Optional[subprocess.Popen]:
        """Start FastAPI backend"""
        print(f"🚀 Starting FastAPI backend on port {self.backend_port}...")
        
        # Set environment for backend
        env = os.environ.copy()
        env["PORT"] = str(self.backend_port)
        
        backend_cmd = [
            "uvicorn", 
            "app.main:app", 
            "--host", "0.0.0.0",
            "--port", str(self.backend_port),
            "--workers", "1"
        ]
        
        if os.getenv("ENVIRONMENT", "development") == "development":
            backend_cmd.append("--reload")
        
        process = subprocess.Popen(backend_cmd, env=env)
        print(f"✅ FastAPI started with PID {process.pid}")
        return process
    
    def start_frontend(self) -> Optional[subprocess.Popen]:
        """Start Streamlit frontend"""
        print(f"🎨 Starting Streamlit frontend on port {self.frontend_port}...")
        
        # Set environment for frontend
        env = os.environ.copy()
        env["API_BASE_URL"] = f"http://localhost:{self.backend_port}"
        
        frontend_cmd = [
            "streamlit", "run", 
            "frontend/app.py",
            "--server.port", str(self.frontend_port),
            "--server.address", "0.0.0.0",
            "--server.headless", "true",
            "--browser.gatherUsageStats", "false"
        ]
        
        process = subprocess.Popen(frontend_cmd, env=env)
        print(f"✅ Streamlit started with PID {process.pid}")
        return process
    
    def wait_for_service(self, port: int, service_name: str, timeout: int = 30):
        """Wait for service to be ready"""
        import socket
        import time
        
        print(f"⏳ Waiting for {service_name} on port {port}...")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    result = s.connect_ex(('localhost', port))
                    if result == 0:
                        print(f"✅ {service_name} is ready on port {port}")
                        return True
            except Exception:
                pass
            
            time.sleep(1)
        
        print(f"❌ {service_name} failed to start within {timeout} seconds")
        return False
    
    def stop_all_services(self):
        """Stop all running services"""
        for process in self.processes:
            if process.poll() is None:  # Process is still running
                print(f"🛑 Stopping process {process.pid}...")
                try:
                    process.terminate()
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    print(f"🔪 Force killing process {process.pid}...")
                    process.kill()
    
    def run(self):
        """Main execution method"""
        print("🌦️ Weather Agent - Multi-Service Launcher")
        print(f"📋 Launch mode: {self.mode}")
        print(f"🏠 Backend port: {self.backend_port}")
        print(f"🎨 Frontend port: {self.frontend_port}")
        print("-" * 50)
        
        # Register signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        try:
            # Start services based on mode
            if self.mode in ["both", "backend"]:
                backend_process = self.start_backend()
                if backend_process:
                    self.processes.append(backend_process)
                    
                    # Wait for backend to be ready before starting frontend
                    if self.mode == "both":
                        self.wait_for_service(self.backend_port, "FastAPI Backend")
            
            if self.mode in ["both", "frontend"]:
                frontend_process = self.start_frontend()
                if frontend_process:
                    self.processes.append(frontend_process)
                    self.wait_for_service(self.frontend_port, "Streamlit Frontend")
            
            if not self.processes:
                print("❌ No services started!")
                return
            
            # Service status
            print("\n" + "=" * 50)
            print("🎉 All services are running!")
            
            if self.mode in ["both", "backend"]:
                print(f"🔗 API Documentation: http://localhost:{self.backend_port}/docs")
                print(f"🔗 API Health: http://localhost:{self.backend_port}/health")
            
            if self.mode in ["both", "frontend"]:
                print(f"🔗 Frontend: http://localhost:{self.frontend_port}")
            
            print("=" * 50)
            print("💡 Press Ctrl+C to stop all services")
            
            # Monitor processes
            while True:
                time.sleep(5)
                
                # Check if any process has died
                for i, process in enumerate(self.processes):
                    if process.poll() is not None:
                        print(f"⚠️ Process {process.pid} has died with code {process.returncode}")
                        self.processes.pop(i)
                        break
                
                if not self.processes:
                    print("❌ All processes have died!")
                    break
        
        except Exception as e:
            print(f"💥 Error: {e}")
        finally:
            self.stop_all_services()


if __name__ == "__main__":
    launcher = ServiceLauncher()
    launcher.run()