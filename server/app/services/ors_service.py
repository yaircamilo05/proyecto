import httpx
from typing import List, Dict, Tuple, Optional
from app.config.settings import settings


class OpenRouteServiceClient:
    """Client for interacting with OpenRouteService API"""
    
    BASE_URL = "https://api.openrouteservice.org"
    
    def __init__(self):
        self.api_key = settings.ORS_API_KEY
        self.headers = {
            "Authorization": self.api_key,
            "Content-Type": "application/json; charset=utf-8",
            "Accept": "application/json, application/geo+json, application/gpx+xml, img/png; charset=utf-8"
        }
    
    async def optimize_route(
        self, 
        coordinates: List[Tuple[float, float]],
        start_coords: Optional[Tuple[float, float]] = None
    ) -> Dict:
        """
        Calculate optimal route for given coordinates using ORS optimization API,
        then get detailed route information using directions API.
        
        Args:
            coordinates: List of (longitude, latitude) tuples for stores
            start_coords: Optional starting position (longitude, latitude). 
                         If None, starts from first store location.
            
        Returns:
            Dictionary with route information including order, distance, and duration
        """
        # Determine starting position
        start_position = start_coords if start_coords else coordinates[0]
        
        # Build request payload for optimization
        jobs = []
        vehicles = [{
            "id": 1,
            "profile": "driving-car",
            "start": list(start_position)  # Start from current position or first store
            # No end specified - will end at last delivery location
        }]
        
        # Create jobs for each location
        for idx, coord in enumerate(coordinates):
            jobs.append({
                "id": idx,
                "location": list(coord)
            })
        
        payload = {
            "jobs": jobs,
            "vehicles": vehicles
        }
        
        async with httpx.AsyncClient() as client:
            # Step 1: Get optimal order from optimization API
            response = await client.post(
                f"{self.BASE_URL}/optimization",
                headers=self.headers,
                json=payload,
                timeout=30.0
            )
            response.raise_for_status()
            data = response.json()
            
            # Extract job order from optimization result
            order = []
            for route in data.get("routes", []):
                steps = route.get("steps", [])
                for step in steps:
                    if step.get("type") == "job" and "job" in step:
                        order.append(step["job"])
            
            # Step 2: Build ordered coordinates for directions API
            # Start position + ordered stores (no return to start)
            ordered_coords = [start_position] + [coordinates[job_idx] for job_idx in order]
            
            # Step 3: Get detailed route with actual distance and duration
            directions_payload = {
                "coordinates": ordered_coords
            }
            
            directions_response = await client.post(
                f"{self.BASE_URL}/v2/directions/driving-car/geojson",
                headers=self.headers,
                json=directions_payload,
                timeout=30.0
            )
            directions_response.raise_for_status()
            directions_data = directions_response.json()
            
            print("Directions Data:", directions_data)
            
            # Extract distance, duration and geometry from GeoJSON response
            features = directions_data.get("features", [])
            if features:
                properties = features[0].get("properties", {})
                summary = properties.get("summary", {})
                geometry = features[0].get("geometry", {})
                
                return {
                    "orden_optimo": order,
                    "distancia_total": summary.get("distance", 0),  # meters
                    "duracion_total": summary.get("duration", 0),  # seconds
                    "geometry": geometry  # GeoJSON geometry (LineString with coordinates)
                }
            
            # Fallback if no features found
            return {
                "orden_optimo": order,
                "distancia_total": 0,
                "duracion_total": 0,
                "geometry": {}
            }
    
    async def get_directions(
        self, 
        coordinates: List[Tuple[float, float]]
    ) -> Dict:
        """
        Get directions for ordered coordinates with geometry.
        
        Args:
            coordinates: Ordered list of (longitude, latitude) tuples
            
        Returns:
            Dictionary with route information including geometry
        """
        payload = {
            "coordinates": [list(coord) for coord in coordinates]
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}/v2/directions/driving-car/geojson",
                headers=self.headers,
                json=payload,
                timeout=30.0
            )
            response.raise_for_status()
            data = response.json()
            
            features = data.get("features", [])
            if features:
                properties = features[0].get("properties", {})
                summary = properties.get("summary", {})
                geometry = features[0].get("geometry", {})
                
                return {
                    "distancia_total": summary.get("distance", 0),  # meters
                    "duracion_total": summary.get("duration", 0),  # seconds
                    "geometry": geometry
                }
            
            return {
                "distancia_total": 0,
                "duracion_total": 0,
                "geometry": {}
            }


ors_client = OpenRouteServiceClient()
