import httpx
from typing import Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class GeolocationService:
    """Service to get the real geolocation of the server based on IP address"""
    
    # Fallback location (Centro de Manizales) in case geolocation fails
    FALLBACK_LAT = 5.0689
    FALLBACK_LON = -75.5174
    
    @staticmethod
    async def get_server_location() -> Tuple[float, float]:
        """
        Get the real location of the server using IP-based geolocation.
        
        Uses ipapi.co free service which provides geolocation based on public IP.
        Falls back to Manizales center coordinates if service is unavailable.
        
        Returns:
            Tuple of (latitude, longitude)
        """
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                # Try ipapi.co first (free, no API key required)
                response = await client.get("https://ipapi.co/json/")
                
                if response.status_code == 200:
                    data = response.json()
                    lat = data.get("latitude")
                    lon = data.get("longitude")
                    
                    if lat is not None and lon is not None:
                        logger.info(f"Server location obtained: {lat}, {lon} ({data.get('city')}, {data.get('country_name')})")
                        return (float(lat), float(lon))
                
                # If ipapi.co fails, try ip-api.com as backup
                logger.warning("ipapi.co failed, trying ip-api.com...")
                response = await client.get("http://ip-api.com/json/")
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("status") == "success":
                        lat = data.get("lat")
                        lon = data.get("lon")
                        
                        if lat is not None and lon is not None:
                            logger.info(f"Server location obtained: {lat}, {lon} ({data.get('city')}, {data.get('country')})")
                            return (float(lat), float(lon))
        
        except Exception as e:
            logger.error(f"Error getting server location: {e}")
        
        # If all attempts fail, use fallback location
        logger.warning(f"Using fallback location: {GeolocationService.FALLBACK_LAT}, {GeolocationService.FALLBACK_LON}")
        return (GeolocationService.FALLBACK_LAT, GeolocationService.FALLBACK_LON)
    
    @staticmethod
    async def get_server_location_coords() -> Tuple[float, float]:
        """
        Get server location in (longitude, latitude) order for ORS API.
        
        Returns:
            Tuple of (longitude, latitude)
        """
        lat, lon = await GeolocationService.get_server_location()
        return (lon, lat)


geolocation_service = GeolocationService()
