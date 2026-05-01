"""
Geometry utility functions for hand landmark processing
Provides distance, angle, palm center, and palm size calculations
"""

import numpy as np


def distance(p1, p2):
    """
    Calculate Euclidean distance between two 3D points
    
    Args:
        p1: Point with x, y, z attributes (MediaPipe landmark)
        p2: Point with x, y, z attributes (MediaPipe landmark)
        
    Returns:
        float: Euclidean distance
    """
    return np.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2 + (p1.z - p2.z)**2)


def angle_between_vectors(v1, v2):
    """
    Calculate angle between two vectors in degrees
    
    Args:
        v1: NumPy array representing first vector
        v2: NumPy array representing second vector
        
    Returns:
        float: Angle in degrees (0-180)
    """
    # Avoid division by zero
    norm_v1 = np.linalg.norm(v1)
    norm_v2 = np.linalg.norm(v2)
    
    if norm_v1 == 0 or norm_v2 == 0:
        return 0.0
    
    cos_angle = np.dot(v1, v2) / (norm_v1 * norm_v2)
    # Clip to avoid numerical errors with arccos
    cos_angle = np.clip(cos_angle, -1.0, 1.0)
    
    return np.degrees(np.arccos(cos_angle))


def compute_y_angle(p1, p2, p3):
    """
    Compute joint angle between 3 points in 3D space
    
    Calculates the angle at vertex p2 between p1-p2 and p2-p3.
    This is the actual joint angle, independent of camera orientation.
    
    Args:
        p1: First point (MediaPipe landmark)
        p2: Vertex point (MediaPipe landmark)
        p3: Third point (MediaPipe landmark)
        
    Returns:
        float: Angle in degrees (0-180)
            - 180°: Fully extended (straight)
            - 90°: Bent at 90 degrees
            - 0°: Fully bent back (rarely occurs)
    """
    # Create 3D vectors from p2 to p1 and p2 to p3
    v1 = np.array([p1.x - p2.x, p1.y - p2.y, p1.z - p2.z])
    v2 = np.array([p3.x - p2.x, p3.y - p2.y, p3.z - p2.z])
    
    # Avoid division by zero
    norm_v1 = np.linalg.norm(v1)
    norm_v2 = np.linalg.norm(v2)
    
    if norm_v1 == 0 or norm_v2 == 0:
        return 180.0  # Default to extended if landmarks overlap
    
    # Calculate angle using dot product
    cos_angle = np.dot(v1, v2) / (norm_v1 * norm_v2)
    cos_angle = np.clip(cos_angle, -1.0, 1.0)
    angle = np.degrees(np.arccos(cos_angle))
    
    return angle


def compute_x_distance(p1, p2, palm_size=None):
    """
    Compute horizontal (X-axis) distance between two points
    
    Args:
        p1: First point (MediaPipe landmark)
        p2: Second point (MediaPipe landmark)
        palm_size: Optional palm size for normalization
        
    Returns:
        float: X-distance (normalized if palm_size provided)
    """
    x_dist = abs(p1.x - p2.x)
    
    if palm_size and palm_size > 0:
        return x_dist / palm_size
    
    return x_dist


def compute_palm_center(landmarks):
    """
    Calculate palm center as mean of 5 key landmarks
    Robust against occlusion (uses Wrist, Index MCP, Middle MCP, Ring MCP, Pinky MCP)
    
    Args:
        landmarks: List of MediaPipe hand landmarks (21 points)
        
    Returns:
        dict: {'x': float, 'y': float, 'z': float} normalized coordinates
    """
    # Key palm landmarks: Wrist (0), Index MCP (5), Middle MCP (9), Ring MCP (13), Pinky MCP (17)
    indices = [0, 5, 9, 13, 17]
    
    x = np.mean([landmarks[i].x for i in indices])
    y = np.mean([landmarks[i].y for i in indices])
    z = np.mean([landmarks[i].z for i in indices])
    
    return {'x': x, 'y': y, 'z': z}


def compute_palm_size(landmarks):
    """
    Calculate palm size as distance from Wrist to Middle MCP
    Used for normalization across different hand sizes and camera distances
    
    Args:
        landmarks: List of MediaPipe hand landmarks (21 points)
        
    Returns:
        float: Palm size (normalized distance)
    """
    # Distance from Wrist (0) to Middle MCP (9)
    return distance(landmarks[0], landmarks[9])


def vector_from_points(p1, p2):
    """
    Create a vector from two points (p2 - p1)
    
    Args:
        p1: Start point with x, y, z attributes
        p2: End point with x, y, z attributes
        
    Returns:
        numpy.ndarray: 3D vector
    """
    return np.array([
        p2.x - p1.x,
        p2.y - p1.y,
        p2.z - p1.z
    ])


def magnitude(vector):
    """
    Calculate magnitude (length) of a vector
    
    Args:
        vector: NumPy array
        
    Returns:
        float: Vector magnitude
    """
    return np.linalg.norm(vector)


def normalize(vector):
    """
    Normalize a vector to unit length
    
    Args:
        vector: NumPy array
        
    Returns:
        numpy.ndarray: Normalized vector (or zero vector if input is zero)
    """
    norm = np.linalg.norm(vector)
    if norm == 0:
        return np.array([0.0, 0.0, 0.0])
    return vector / norm


def cross(v1, v2):
    """
    Compute cross product of two 3D vectors
    
    Args:
        v1: First 3D vector (NumPy array)
        v2: Second 3D vector (NumPy array)
        
    Returns:
        numpy.ndarray: Cross product v1 x v2
    """
    return np.cross(v1, v2)


def compute_palm_plane(landmarks):
    """
    Compute the palm plane using the 4 MCP joints (Index, Middle, Ring, Pinky)
    The plane is defined by its origin (center of MCPs) and normal vector
    
    Args:
        landmarks: List of MediaPipe hand landmarks (21 points)
        
    Returns:
        tuple: (origin, normal_vector)
            - origin: np.array [x, y, z] - center point of the palm plane
            - normal_vector: np.array [x, y, z] - normalized normal to the plane
    """
    # MCP joint indices: Index (5), Middle (9), Ring (13), Pinky (17)
    mcp_indices = [5, 9, 13, 17]
    
    # Get MCP positions as numpy arrays
    mcps = [np.array([landmarks[i].x, landmarks[i].y, landmarks[i].z]) for i in mcp_indices]
    
    # Origin: center of all MCP joints
    origin = np.mean(mcps, axis=0)
    
    # Compute two vectors in the plane
    # v1: Index MCP -> Pinky MCP (across the palm)
    v1 = mcps[3] - mcps[0]  # Pinky - Index
    
    # v2: Middle of Index+Pinky -> Middle of Middle+Ring (along the palm)
    mid1 = (mcps[0] + mcps[3]) / 2  # Mid of Index and Pinky
    mid2 = (mcps[1] + mcps[2]) / 2  # Mid of Middle and Ring
    v2 = mid2 - mid1
    
    # Normal vector: cross product of the two vectors
    normal = normalize(cross(v1, v2))
    
    return origin, normal


def distance_point_to_plane(point, plane_origin, plane_normal):
    """
    Calculate signed distance from a point to a plane
    
    Positive distance: point is on the side the normal points to (extended finger)
    Negative distance: point is on the opposite side (curled finger)
    
    Args:
        point: Point as MediaPipe landmark or np.array [x, y, z]
        plane_origin: Plane origin as np.array [x, y, z]
        plane_normal: Plane normal vector as np.array [x, y, z] (should be normalized)
        
    Returns:
        float: Signed distance from point to plane
    """
    # Convert point to numpy array if it's a MediaPipe landmark
    if hasattr(point, 'x'):
        point_vec = np.array([point.x, point.y, point.z])
    else:
        point_vec = np.array(point)
    
    # Vector from plane origin to point
    point_to_origin = point_vec - plane_origin
    
    # Signed distance: dot product with normal
    return np.dot(point_to_origin, plane_normal)


def build_hand_coordinate_system(landmarks):
    """
    Build a local coordinate system for the hand
    
    The coordinate system is defined as:
    - Origin: Wrist (landmark 0)
    - Y-axis: Wrist -> Middle MCP (roughly vertical along palm)
    - Z-axis: Normal to palm plane (pointing away from palm)
    - X-axis: Cross product of Y and Z (roughly horizontal across palm)
    
    Args:
        landmarks: List of MediaPipe hand landmarks (21 points)
        
    Returns:
        tuple: (origin, x_axis, y_axis, z_axis)
            All axes are normalized unit vectors as np.arrays
    """
    # Origin: Wrist
    wrist = landmarks[0]
    origin = np.array([wrist.x, wrist.y, wrist.z])
    
    # Y-axis: Wrist to Middle MCP
    middle_mcp = landmarks[9]
    y_axis_raw = np.array([
        middle_mcp.x - wrist.x,
        middle_mcp.y - wrist.y,
        middle_mcp.z - wrist.z
    ])
    y_axis = normalize(y_axis_raw)
    
    # Get palm plane to determine Z-axis
    _, palm_normal = compute_palm_plane(landmarks)
    z_axis = normalize(palm_normal)
    
    # X-axis: perpendicular to both Y and Z
    x_axis = normalize(cross(y_axis, z_axis))
    
    # Re-orthogonalize: ensure Y is perpendicular to X and Z
    y_axis = normalize(cross(z_axis, x_axis))
    
    return origin, x_axis, y_axis, z_axis


def compute_joint_angle_in_local_frame(landmarks, mcp_idx, pip_idx, tip_idx, hand_frame):
    """
    Compute the finger curl angle in the local hand coordinate system
    
    Projects the finger vectors onto the YZ plane (ignoring X) to get the
    curl angle independent of hand rotation around the Y-axis.
    
    Args:
        landmarks: List of MediaPipe hand landmarks
        mcp_idx: Index of MCP joint
        pip_idx: Index of PIP joint
        tip_idx: Index of fingertip
        hand_frame: Tuple (origin, x_axis, y_axis, z_axis) from build_hand_coordinate_system
        
    Returns:
        float: Angle in degrees (0° = fully curled, 180° = fully extended)
    """
    origin, x_axis, y_axis, z_axis = hand_frame
    
    # Get joint positions in world space
    mcp_pos = np.array([landmarks[mcp_idx].x, landmarks[mcp_idx].y, landmarks[mcp_idx].z])
    pip_pos = np.array([landmarks[pip_idx].x, landmarks[pip_idx].y, landmarks[pip_idx].z])
    tip_pos = np.array([landmarks[tip_idx].x, landmarks[tip_idx].y, landmarks[tip_idx].z])
    
    # Convert to local coordinate system
    mcp_local = mcp_pos - origin
    pip_local = pip_pos - origin
    tip_local = tip_pos - origin
    
    # Project onto YZ plane by removing X component
    mcp_proj = pip_local - np.dot(mcp_local, x_axis) * x_axis
    pip_proj = pip_local - np.dot(pip_local, x_axis) * x_axis
    tip_proj = tip_local - np.dot(tip_local, x_axis) * x_axis
    
    # Vectors in the YZ plane
    v1 = normalize(pip_proj - mcp_proj)  # MCP to PIP
    v2 = normalize(tip_proj - pip_proj)  # PIP to TIP
    
    # Angle between the two vectors
    angle = angle_between_vectors(v1, v2)
    
    return angle


