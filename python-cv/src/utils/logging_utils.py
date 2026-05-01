"""
Logging Utilities - Structured logging for gesture recognition
Provides JSON logging and optional telemetry (opt-in only)
"""

import json
import os
import time
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional


class LogLevel(str, Enum):
    """Log level enum"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class GestureLogger:
    """
    Structured logger for gesture recognition events
    
    Features:
    - JSON-formatted logs
    - File rotation (by size)
    - Optional console output
    - NO PII (Personal Identifiable Information)
    """
    
    def __init__(self, log_dir='logs', log_file='gestures.jsonl', max_size_mb=10, console_output=True):
        """
        Initialize logger
        
        Args:
            log_dir (str): Directory for log files
            log_file (str): Log filename
            max_size_mb (int): Maximum log file size in MB before rotation
            console_output (bool): Also print to console
        """
        self.log_dir = log_dir
        self.log_file = os.path.join(log_dir, log_file)
        self.max_size_bytes = max_size_mb * 1024 * 1024
        self.console_output = console_output
        
        # Create log directory if not exists
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
            print(f"[Logger] Created log directory: {log_dir}")
        
        print(f"[Logger] Logging to: {self.log_file}")
    
    def _rotate_if_needed(self):
        """Rotate log file if it exceeds max size"""
        if not os.path.exists(self.log_file):
            return
        
        file_size = os.path.getsize(self.log_file)
        if file_size >= self.max_size_bytes:
            # Rotate: rename old file with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            rotated_file = self.log_file.replace('.jsonl', f'_{timestamp}.jsonl')
            os.rename(self.log_file, rotated_file)
            print(f"[Logger] Rotated log file: {rotated_file}")
    
    def _write_log(self, log_entry: Dict[str, Any]):
        """Write log entry to file"""
        self._rotate_if_needed()
        
        try:
            with open(self.log_file, 'a') as f:
                f.write(json.dumps(log_entry) + '\n')
        except Exception as e:
            print(f"[Logger] Error writing log: {e}")
    
    def log(self, level: LogLevel, event: str, data: Optional[Dict[str, Any]] = None):
        """
        Log an event
        
        Args:
            level (LogLevel): Log level
            event (str): Event name/description
            data (dict): Additional data (NO PII!)
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'ts': time.time(),
            'level': level.value,
            'event': event,
            'data': data or {}
        }
        
        # Write to file
        self._write_log(log_entry)
        
        # Optional console output
        if self.console_output and level in [LogLevel.WARNING, LogLevel.ERROR, LogLevel.CRITICAL]:
            print(f"[{level.value}] {event}: {data}")
    
    def log_state_transition(self, from_state: str, to_state: str, reason: str = ""):
        """Log FSM state transition"""
        self.log(LogLevel.INFO, "state_transition", {
            'from_state': from_state,
            'to_state': to_state,
            'reason': reason
        })
    
    def log_action(self, action: str, dry_run: bool):
        """Log mouse action"""
        self.log(LogLevel.INFO, "action", {
            'action': action,
            'dry_run': dry_run
        })
    
    def log_performance(self, fps: float, latency_ms: float):
        """Log performance metrics"""
        self.log(LogLevel.DEBUG, "performance", {
            'fps': fps,
            'latency_ms': latency_ms
        })
    
    def log_error(self, error_type: str, message: str, stacktrace: Optional[str] = None):
        """Log error"""
        self.log(LogLevel.ERROR, "error", {
            'error_type': error_type,
            'message': message,
            'stacktrace': stacktrace
        })


class TelemetryCollector:
    """
    Optional telemetry collector (OPT-IN ONLY)
    
    Collects aggregate metrics:
    - State transition counts
    - Action counts
    - FPS statistics
    - Error counts
    
    NO PII, NO raw frames, NO sensitive data
    """
    
    def __init__(self, enabled=False):
        """
        Initialize telemetry
        
        Args:
            enabled (bool): Enable telemetry collection (default: False)
        """
        self.enabled = enabled
        
        if not enabled:
            print("[Telemetry] Disabled (opt-in required)")
            return
        
        print("[Telemetry] Enabled (opt-in)")
        
        # Metrics
        self.state_transitions = {}
        self.action_counts = {}
        self.fps_samples = []
        self.error_counts = {}
        self.session_start = time.time()
    
    def record_state_transition(self, from_state: str, to_state: str):
        """Record state transition"""
        if not self.enabled:
            return
        
        key = f"{from_state}→{to_state}"
        self.state_transitions[key] = self.state_transitions.get(key, 0) + 1
    
    def record_action(self, action: str):
        """Record action"""
        if not self.enabled:
            return
        
        self.action_counts[action] = self.action_counts.get(action, 0) + 1
    
    def record_fps(self, fps: float):
        """Record FPS sample"""
        if not self.enabled:
            return
        
        self.fps_samples.append(fps)
        
        # Keep only last 100 samples
        if len(self.fps_samples) > 100:
            self.fps_samples.pop(0)
    
    def record_error(self, error_type: str):
        """Record error occurrence"""
        if not self.enabled:
            return
        
        self.error_counts[error_type] = self.error_counts.get(error_type, 0) + 1
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Get telemetry summary
        
        Returns:
            dict: Aggregate metrics (NO PII)
        """
        if not self.enabled:
            return {}
        
        import statistics
        
        session_duration = time.time() - self.session_start
        
        return {
            'session_duration_s': session_duration,
            'state_transitions': self.state_transitions,
            'action_counts': self.action_counts,
            'fps_stats': {
                'mean': statistics.mean(self.fps_samples) if self.fps_samples else 0,
                'median': statistics.median(self.fps_samples) if self.fps_samples else 0,
                'min': min(self.fps_samples) if self.fps_samples else 0,
                'max': max(self.fps_samples) if self.fps_samples else 0
            },
            'error_counts': self.error_counts,
            'total_transitions': sum(self.state_transitions.values()),
            'total_actions': sum(self.action_counts.values()),
            'total_errors': sum(self.error_counts.values())
        }
    
    def print_summary(self):
        """Print telemetry summary to console"""
        if not self.enabled:
            print("[Telemetry] Disabled")
            return
        
        summary = self.get_summary()
        
        print("\n" + "="*60)
        print("Telemetry Summary")
        print("="*60)
        print(f"Session Duration: {summary['session_duration_s']:.1f}s")
        print(f"\nState Transitions: {summary['total_transitions']}")
        for transition, count in sorted(summary['state_transitions'].items(), key=lambda x: x[1], reverse=True):
            print(f"  {transition}: {count}")
        
        print(f"\nActions: {summary['total_actions']}")
        for action, count in sorted(summary['action_counts'].items(), key=lambda x: x[1], reverse=True):
            print(f"  {action}: {count}")
        
        print(f"\nFPS Statistics:")
        print(f"  Mean: {summary['fps_stats']['mean']:.1f}")
        print(f"  Median: {summary['fps_stats']['median']:.1f}")
        print(f"  Range: {summary['fps_stats']['min']:.1f} - {summary['fps_stats']['max']:.1f}")
        
        if summary['total_errors'] > 0:
            print(f"\nErrors: {summary['total_errors']}")
            for error_type, count in sorted(summary['error_counts'].items(), key=lambda x: x[1], reverse=True):
                print(f"  {error_type}: {count}")
        
        print("="*60 + "\n")


# Example usage
if __name__ == "__main__":
    # Test logger
    logger = GestureLogger(log_dir='logs', console_output=True)
    
    logger.log(LogLevel.INFO, "app_start", {'version': '1.0.0'})
    logger.log_state_transition("IDLE", "READY", "fingers extended")
    logger.log_action("left_click", dry_run=True)
    logger.log_performance(fps=28.5, latency_ms=35.2)
    logger.log_error("MediaPipeError", "Failed to detect hand", stacktrace="...")
    
    print("\nLog written to: logs/gestures.jsonl")
    
    # Test telemetry
    telemetry = TelemetryCollector(enabled=True)
    
    telemetry.record_state_transition("IDLE", "READY")
    telemetry.record_state_transition("READY", "POINTER_ACTIVE")
    telemetry.record_action("left_click")
    telemetry.record_action("left_click")
    telemetry.record_action("right_click")
    telemetry.record_fps(28.5)
    telemetry.record_fps(29.1)
    telemetry.record_fps(27.8)
    
    telemetry.print_summary()



