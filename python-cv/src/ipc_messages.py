"""
IPC Message Schema - Message validation and serialization for WebSocket IPC
Uses Pydantic for type-safe message handling
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from enum import Enum


class MessageType(str, Enum):
    """Message type enum"""
    STATE_UPDATE = "state_update"
    CONFIG_UPDATE = "config_update"
    CONFIG_ACK = "config_ack"
    CALIBRATION = "calibration"
    PING = "ping"
    PONG = "pong"


class FingerState(BaseModel):
    """State of a single finger"""
    extended: bool
    ratio: float = Field(..., ge=0.0, le=2.0)
    angle: float = Field(..., ge=0.0, le=180.0)


class PalmCenter(BaseModel):
    """Palm center coordinates (normalized 0-1)"""
    x: float = Field(..., ge=0.0, le=1.0)
    y: float = Field(..., ge=0.0, le=1.0)
    z: float


class StateUpdateMessage(BaseModel):
    """
    State update message (Python → Electron)
    Broadcast at configured Hz (default 10 Hz)
    """
    type: MessageType = MessageType.STATE_UPDATE
    ts: float
    state: str  # FSM state name
    palm_center: PalmCenter
    palm_delta: float
    palm_size: float
    fingers: Dict[str, FingerState]
    action: Optional[str] = None  # 'left_click', 'right_click', 'scroll_up', 'scroll_down'
    scroll_amount: Optional[float] = None
    is_fist: bool
    dry_run: bool
    fps: float
    
    class Config:
        use_enum_values = True


class ConfigUpdateMessage(BaseModel):
    """
    Configuration update message (Electron → Python)
    Sent when user changes settings in UI
    """
    type: MessageType = MessageType.CONFIG_UPDATE
    params: Dict[str, Any]
    
    class Config:
        use_enum_values = True


class ConfigAckMessage(BaseModel):
    """
    Configuration acknowledgment (Python → Electron)
    Confirms config update was received
    """
    type: MessageType = MessageType.CONFIG_ACK
    status: str  # 'ok' or 'error'
    updated: list[str]  # Keys that were updated
    error: Optional[str] = None
    
    class Config:
        use_enum_values = True


class CalibrationMessage(BaseModel):
    """
    Calibration progress message (Python → Electron)
    Sent during calibration routine
    """
    type: MessageType = MessageType.CALIBRATION
    step: str  # 'palm_size_measure', 'sensitivity_test', etc.
    progress: float = Field(..., ge=0.0, le=1.0)  # 0.0 to 1.0
    message: str  # Human-readable message
    palm_size_avg: Optional[float] = None
    samples: Optional[int] = None
    
    class Config:
        use_enum_values = True


class PingMessage(BaseModel):
    """Ping message (Electron → Python)"""
    type: MessageType = MessageType.PING
    
    class Config:
        use_enum_values = True


class PongMessage(BaseModel):
    """Pong message (Python → Electron)"""
    type: MessageType = MessageType.PONG
    ts: float
    
    class Config:
        use_enum_values = True


def serialize_state_update(
    ts: float,
    state: str,
    palm_center: dict,
    palm_delta: float,
    palm_size: float,
    fingers: dict,
    action: Optional[str],
    scroll_amount: Optional[float],
    is_fist: bool,
    dry_run: bool,
    fps: float
) -> dict:
    """
    Helper to create state update message dict
    
    Returns:
        dict: Serialized message (ready for JSON)
    """
    # Convert fingers dict to FingerState models
    finger_states = {}
    for name, state_dict in fingers.items():
        finger_states[name] = {
            'extended': state_dict['extended'],
            'ratio': state_dict['ratio'],
            'angle': state_dict['angle']
        }
    
    message = StateUpdateMessage(
        ts=ts,
        state=state,
        palm_center=PalmCenter(**palm_center),
        palm_delta=palm_delta,
        palm_size=palm_size,
        fingers=finger_states,
        action=action,
        scroll_amount=scroll_amount,
        is_fist=is_fist,
        dry_run=dry_run,
        fps=fps
    )
    
    return message.model_dump()


def parse_config_update(message_json: dict) -> Optional[Dict[str, Any]]:
    """
    Parse config update message
    
    Args:
        message_json: Raw JSON message dict
        
    Returns:
        dict or None: Parsed params, or None if invalid
    """
    try:
        message = ConfigUpdateMessage(**message_json)
        return message.params
    except Exception as e:
        print(f"[IPC] Error parsing config update: {e}")
        return None


# Example usage
if __name__ == "__main__":
    # Test state update serialization
    state_dict = serialize_state_update(
        ts=1767697800.123,
        state="POINTER_ACTIVE",
        palm_center={'x': 0.45, 'y': 0.33, 'z': 0.0},
        palm_delta=0.01,
        palm_size=0.15,
        fingers={
            'index': {'extended': True, 'ratio': 0.65, 'angle': 78.0},
            'middle': {'extended': True, 'ratio': 0.60, 'angle': 75.0},
            'thumb': {'extended': False, 'ratio': 0.45, 'angle': 45.0},
            'ring': {'extended': False, 'ratio': 0.38, 'angle': 40.0},
            'pinky': {'extended': False, 'ratio': 0.35, 'angle': 38.0}
        },
        action='left_click',
        scroll_amount=None,
        is_fist=False,
        dry_run=True,
        fps=28.3
    )
    
    import json
    print("State Update Message:")
    print(json.dumps(state_dict, indent=2))
    
    # Test config update parsing
    config_json = {
        'type': 'config_update',
        'params': {
            'sensitivity_x': 1800,
            'dry_run': False
        }
    }
    
    params = parse_config_update(config_json)
    print("\nParsed Config Update:")
    print(params)



