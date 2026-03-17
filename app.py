"""
GPS Chatbot - Campus Navigation Web Application
Using Dijkstra's Algorithm for optimal pathfinding
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import heapq
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)

# ============================================================================
# DIJKSTRA'S ALGORITHM FOR SHORTEST PATH FINDING
# ============================================================================

def dijkstra_shortest_path(graph, start, end):
    """
    Dijkstra's algorithm to find the shortest path between two nodes.
    Time Complexity: O((V + E) log V) where V is vertices and E is edges
    Space Complexity: O(V)
    
    Args:
        graph: Adjacency list representation of the campus map
        start: Starting node
        end: Destination node
    
    Returns:
        tuple: (shortest_distance, optimal_path, building_info)
    """
    # Priority queue: (distance, node, path, turn_directions)
    pq = [(0, start, [start], [])]
    visited = set()
    distances = {node: float('inf') for node in graph}
    distances[start] = 0
    
    while pq:
        current_distance, current_node, path, directions = heapq.heappop(pq)
        
        if current_node in visited:
            continue
            
        visited.add(current_node)
        
        if current_node == end:
            return {
                'distance': current_distance,
                'path': path,
                'directions': directions,
                'waypoints': len(path) - 1,
                'estimated_time': round(current_distance / 1.4),  # ~1.4 m/s walking speed
                'success': True
            }
        
        for neighbor, weight, turn_info in graph.get(current_node, []):
            if neighbor not in visited:
                new_distance = current_distance + weight
                
                if new_distance < distances[neighbor]:
                    distances[neighbor] = new_distance
                    new_path = path + [neighbor]
                    new_directions = directions + [turn_info]
                    
                    heapq.heappush(pq, (
                        new_distance,
                        neighbor,
                        new_path,
                        new_directions
                    ))
    
    return {
        'distance': float('inf'),
        'path': [],
        'directions': [],
        'waypoints': 0,
        'estimated_time': 0,
        'success': False
    }

# ============================================================================
# CAMPUS MAP WITH ENHANCED METADATA
# ============================================================================

CAMPUS_MAP = {
    'Gate': [
        ('AdminBlock', 5, 'Head northeast'),
        ('Library', 7, 'Walk north'),
    ],
    'AdminBlock': [
        ('Gate', 5, 'Head southwest'),
        ('ChemicalBuilding', 10, 'Head east'),
        ('Library', 3, 'Head northwest'),
    ],
    'Library': [
        ('Gate', 7, 'Head south'),
        ('AdminBlock', 3, 'Head southeast'),
        ('AppliedScience', 8, 'Walk east'),
    ],
    'ChemicalBuilding': [
        ('AdminBlock', 10, 'Head west'),
        ('AppliedScience', 2, 'Head north'),
    ],
    'AppliedScience': [
        ('Library', 8, 'Head west'),
        ('ChemicalBuilding', 2, 'Head south'),
    ]
}

# Building metadata for enhanced UX
BUILDING_INFO = {
    'Gate': {
        'name': 'Main Gate',
        'description': 'Campus entrance and main reception',
        'icon': '🚪',
        'services': ['Information Desk', 'Security'],
        'coordinates': {'lat': 33.6422, 'lng': 74.3068}
    },
    'AdminBlock': {
        'name': 'Administration Block',
        'description': 'Academic and administrative offices',
        'icon': '🏢',
        'services': ['Registrar', 'Dean Office'],
        'coordinates': {'lat': 33.6428, 'lng': 74.3075}
    },
    'Library': {
        'name': 'Central Library',
        'description': 'Main library with study areas and digital resources',
        'icon': '📚',
        'services': ['Book Lending', 'Study Rooms', 'Computer Lab'],
        'coordinates': {'lat': 33.6415, 'lng': 74.3065}
    },
    'ChemicalBuilding': {
        'name': 'Chemical Engineering Building',
        'description': 'Chemistry and chemical engineering laboratories',
        'icon': '⚗️',
        'services': ['Labs', 'Research Facilities'],
        'coordinates': {'lat': 33.6435, 'lng': 74.3082}
    },
    'AppliedScience': {
        'name': 'Applied Sciences Block',
        'description': 'Engineering and applied sciences departments',
        'icon': '🔬',
        'services': ['Classrooms', 'Workshops'],
        'coordinates': {'lat': 33.6433, 'lng': 74.3085}
    }
}

# ============================================================================
# FLASK ROUTES
# ============================================================================

@app.route('/')
def index():
    """Serve the main chatbot interface"""
    return render_template('index.html')

@app.route('/api/buildings', methods=['GET'])
def get_buildings():
    """Get list of all buildings on campus"""
    buildings = []
    for key, info in BUILDING_INFO.items():
        buildings.append({
            'id': key,
            'name': info['name'],
            'icon': info['icon'],
            'description': info['description']
        })
    return jsonify(sorted(buildings, key=lambda x: x['name']))

@app.route('/api/building/<building_id>', methods=['GET'])
def get_building_detail(building_id):
    """Get detailed information about a specific building"""
    if building_id not in BUILDING_INFO:
        return jsonify({'error': 'Building not found'}), 404
    
    info = BUILDING_INFO[building_id]
    return jsonify({
        'id': building_id,
        **info
    })

@app.route('/api/directions', methods=['POST'])
def get_directions():
    """Calculate optimal route using Dijkstra's algorithm"""
    data = request.get_json()
    start = data.get('start')
    end = data.get('end')
    
    if not start or not end:
        return jsonify({'error': 'Start and end locations are required'}), 400
    
    if start not in CAMPUS_MAP or end not in CAMPUS_MAP:
        return jsonify({'error': 'Invalid location'}), 404
    
    if start == end:
        return jsonify({
            'message': "You're already at your destination!",
            'distance': 0,
            'path': [start],
            'directions': [],
            'estimated_time': 0,
            'waypoints': 0,
            'success': True,
            'start_info': BUILDING_INFO[start],
            'end_info': BUILDING_INFO[end]
        })
    
    result = dijkstra_shortest_path(CAMPUS_MAP, start, end)
    
    if result['success']:
        # Enhance result with building information
        result['start_info'] = BUILDING_INFO[start]
        result['end_info'] = BUILDING_INFO[end]
        result['path_details'] = [
            {
                'building': building,
                **BUILDING_INFO[building]
            }
            for building in result['path']
        ]
    
    return jsonify(result)

@app.route('/api/search', methods=['GET'])
def search_buildings():
    """Search buildings by name or description"""
    query = request.args.get('q', '').lower()
    
    if not query:
        return jsonify([])
    
    results = []
    for key, info in BUILDING_INFO.items():
        if (query in info['name'].lower() or 
            query in info['description'].lower() or
            query in ' '.join(info['services']).lower()):
            results.append({
                'id': key,
                'name': info['name'],
                'icon': info['icon'],
                'description': info['description']
            })
    
    return jsonify(results)

@app.route('/api/chat', methods=['POST'])
def chat():
    """Natural language processing for directions"""
    data = request.get_json()
    message = data.get('message', '').lower().strip()
    
    if not message:
        return jsonify({'error': 'Message is required'}), 400
    
    # Simple NLP to extract building names
    buildings_mentioned = []
    for key, info in BUILDING_INFO.items():
        if (key.lower() in message or 
            info['name'].lower() in message or
            any(service.lower() in message for service in info['services'])):
            buildings_mentioned.append({
                'id': key,
                'name': info['name'],
                'icon': info['icon']
            })
    
    response = {
        'message': message,
        'timestamp': datetime.now().isoformat(),
        'buildings_found': buildings_mentioned,
        'action': None
    }
    
    # Determine chat action
    if 'route' in message or 'way' in message or 'how' in message or 'direction' in message:
        response['action'] = 'get_directions'
    elif 'find' in message or 'where' in message or 'search' in message:
        response['action'] = 'search'
    elif 'hello' in message or 'hi' in message or 'help' in message:
        response['action'] = 'greeting'
        response['response_text'] = "👋 Welcome to Campus Navigation! I can help you find your way around. Try asking me 'How do I get to the library?' or 'Where is the admin block?'"
    
    return jsonify(response)

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() in ['1', 'true', 'yes']
    app.run(debug=debug, host='0.0.0.0', port=port)
