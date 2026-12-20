import sys
import json
import urllib.request
import urllib.error
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# Aureum Micro-SaaS Core: Satellite Data Analysis Engine & HTTP API
class AureumEngine:
    @staticmethod
    def calculate_ndvi(nir: float, red: float) -> float:
        """Calculate Normalized Difference Vegetation Index (NDVI) for Agriculture & Real Estate."""
        if (nir + red) == 0:
            return 0.0
        return round((nir - red) / (nir + red), 4)

    @staticmethod
    def analyze_location(lat: float, lon: float) -> dict:
        # Simulated satellite spectral response data processing
        # In production, this interfaces with Satellite Data APIs
        simulated_nir = 0.65
        simulated_red = 0.15
        ndvi = AureumEngine.calculate_ndvi(simulated_nir, simulated_red)
        
        health_status = "Excellent" if ndvi > 0.4 else "Moderate" if ndvi > 0.2 else "Poor"
        
        return {
            "latitude": lat,
            "longitude": lon,
            "ndvi_score": ndvi,
            "vegetation_health": health_status,
            "commercial_use_case": "Smart Agriculture / Land Evaluation",
            "status": "Success"
        }

class AureumHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        if parsed_path.path == '/api/analyze':
            query_params = parse_qs(parsed_path.query)
            try:
                lat = float(query_params.get('lat', [24.7136])[0])
                lon = float(query_params.get('lon', [46.6753])[0])
                
                result = AureumEngine.analyze_location(lat, lon)
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(result).encode('utf-8'))
            except Exception as e:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))
        else:
            self.send_response(404)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"message": "Aureum Satellite SaaS API. Use /api/analyze?lat=XX&lon=YY"}).encode('utf-8'))

def run_self_test():
    print("Running Aureum Self-Test...")
    # Test NDVI logic
    test_ndvi = AureumEngine.calculate_ndvi(0.8, 0.2)
    assert -1.0 <= test_ndvi <= 1.0, "NDVI out of bounds"
    
    # Test location analysis
    analysis = AureumEngine.analyze_location(24.7136, 46.6753)
    assert "ndvi_score" in analysis, "Missing ndvi_score"
    assert analysis["status"] == "Success", "Analysis failed"
    
    print(f"Self-Test Passed Successfully! Sample Output: {json.dumps(analysis, indent=2)}")
    sys.exit(0)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--self-test':
        run_self_test()
    else:
        port = 8080
        server = HTTPServer(('0.0.0.0', port), AureumHandler)
        print(f"Aureum Micro-SaaS Server running on port {port}...")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server.")
            server.server_close()