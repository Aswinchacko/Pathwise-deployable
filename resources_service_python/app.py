from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import random
import time
from datetime import datetime
import uuid

app = Flask(__name__)
CORS(app, origins=['http://localhost:5173'])

# Mock data for resources
MOCK_RESOURCES = [
    {
        "id": "react-tutorial-1",
        "title": "React Hooks Complete Guide",
        "description": "Learn React Hooks with practical examples and real-world applications",
        "url": "https://react.dev/learn/state-a-components-memory",
        "type": "Tutorial",
        "difficulty": "Beginner",
        "duration": "30 min",
        "domain": "Frontend Development",
        "skill": "React",
        "source": "React Docs",
        "color": "#3B82F6",
        "tags": ["react", "hooks", "javascript"],
        "rating": 4.8,
        "isActive": True,
        "lastScraped": datetime.now().isoformat(),
        "metadata": {
            "author": "React Team",
            "language": "English",
            "lastUpdated": "2024-01-15"
        }
    },
    {
        "id": "js-async-1",
        "title": "JavaScript Async/Await Mastery",
        "description": "Master asynchronous JavaScript programming with async/await patterns",
        "url": "https://javascript.info/async-await",
        "type": "Guide",
        "difficulty": "Intermediate",
        "duration": "45 min",
        "domain": "Frontend Development",
        "skill": "JavaScript",
        "source": "JavaScript.info",
        "color": "#F59E0B",
        "tags": ["javascript", "async", "promises"],
        "rating": 4.6,
        "isActive": True,
        "lastScraped": datetime.now().isoformat(),
        "metadata": {
            "author": "JavaScript.info",
            "language": "English"
        }
    },
    {
        "id": "python-ml-1",
        "title": "Machine Learning with Python",
        "description": "Complete guide to machine learning using Python and scikit-learn",
        "url": "https://scikit-learn.org/stable/tutorial/index.html",
        "type": "Course",
        "difficulty": "Advanced",
        "duration": "2 hours",
        "domain": "Data Science & AI",
        "skill": "Python",
        "source": "Scikit-learn",
        "color": "#10B981",
        "tags": ["python", "machine-learning", "scikit-learn"],
        "rating": 4.7,
        "isActive": True,
        "lastScraped": datetime.now().isoformat(),
        "metadata": {
            "author": "Scikit-learn Team",
            "language": "English"
        }
    }
]

def generate_mock_resources(query, max_results=5):
    """Generate mock resources based on query"""
    resources = []
    query_lower = query.lower()
    
    # Generate resources based on query
    for i in range(min(max_results, 5)):
        resource_types = ['Tutorial', 'Course', 'Documentation', 'Video', 'Article', 'Project']
        difficulties = ['Beginner', 'Intermediate', 'Advanced']
        durations = ['10 min', '30 min', '1 hour', '2 hours', '1 day']
        domains = ['Frontend Development', 'Backend Development', 'Data Science & AI', 'Mobile Development', 'DevOps & Cloud']
        
        resource = {
            "id": f"mock-{query_lower.replace(' ', '-')}-{i+1}-{int(time.time())}",
            "title": f"{query} - {resource_types[i % len(resource_types)]} {i+1}",
            "description": f"Comprehensive {resource_types[i % len(resource_types)].lower()} about {query} with practical examples",
            "url": f"https://example.com/{query_lower.replace(' ', '-')}-{i+1}",
            "type": resource_types[i % len(resource_types)],
            "difficulty": difficulties[i % len(difficulties)],
            "duration": durations[i % len(durations)],
            "domain": domains[i % len(domains)],
            "skill": query,
            "source": "MockSource",
            "color": f"#{random.randint(0, 16777215):06x}",
            "tags": [query_lower, resource_types[i % len(resource_types)].lower()],
            "rating": round(random.uniform(3.5, 5.0), 1),
            "isActive": True,
            "lastScraped": datetime.now().isoformat(),
            "metadata": {
                "mockResource": True,
                "scrapedAt": datetime.now().isoformat()
            }
        }
        resources.append(resource)
    
    return resources

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "ok",
        "timestamp": datetime.now().isoformat(),
        "uptime": time.time(),
        "version": "1.0.0",
        "environment": "development",
        "services": {
            "mongodb": {
                "status": "mocked",
                "note": "Running in standalone mode"
            },
            "redis": {
                "status": "unavailable",
                "note": "Redis is optional for this service"
            }
        }
    })

@app.route('/', methods=['GET'])
def root():
    """Root endpoint"""
    return jsonify({
        "message": "PathWise Resources Service API (Python)",
        "version": "1.0.0",
        "status": "operational",
        "mode": "standalone",
        "endpoints": {
            "health": "/health",
            "resources": "/api/resources",
            "scraping": "/api/scraping"
        }
    })

@app.route('/api/resources', methods=['GET'])
def get_resources():
    """Get all resources with optional filters"""
    domain = request.args.get('domain')
    resource_type = request.args.get('type')
    difficulty = request.args.get('difficulty')
    search = request.args.get('search')
    limit = int(request.args.get('limit', 50))
    offset = int(request.args.get('offset', 0))
    
    # Filter resources
    filtered_resources = MOCK_RESOURCES.copy()
    
    if domain:
        filtered_resources = [r for r in filtered_resources if domain.lower() in r['domain'].lower()]
    
    if resource_type:
        filtered_resources = [r for r in filtered_resources if r['type'] == resource_type]
    
    if difficulty:
        filtered_resources = [r for r in filtered_resources if r['difficulty'] == difficulty]
    
    if search:
        search_lower = search.lower()
        filtered_resources = [r for r in filtered_resources if 
                            search_lower in r['title'].lower() or 
                            search_lower in r['description'].lower()]
    
    # Apply pagination
    total = len(filtered_resources)
    paginated_resources = filtered_resources[offset:offset + limit]
    
    return jsonify({
        "success": True,
        "resources": paginated_resources,
        "pagination": {
            "total": total,
            "limit": limit,
            "offset": offset,
            "hasMore": total > offset + limit
        }
    })

@app.route('/api/resources/search', methods=['GET'])
def search_resources():
    """Search resources"""
    query = request.args.get('q')
    domain = request.args.get('domain')
    resource_type = request.args.get('type')
    difficulty = request.args.get('difficulty')
    limit = int(request.args.get('limit', 50))
    
    if not query:
        return jsonify({
            "success": False,
            "error": "Search query is required"
        }), 400
    
    # Filter resources based on search query
    filtered_resources = MOCK_RESOURCES.copy()
    query_lower = query.lower()
    
    filtered_resources = [r for r in filtered_resources if 
                        query_lower in r['title'].lower() or 
                        query_lower in r['description'].lower() or
                        query_lower in r['skill'].lower()]
    
    if domain:
        filtered_resources = [r for r in filtered_resources if domain.lower() in r['domain'].lower()]
    
    if resource_type:
        filtered_resources = [r for r in filtered_resources if r['type'] == resource_type]
    
    if difficulty:
        filtered_resources = [r for r in filtered_resources if r['difficulty'] == difficulty]
    
    # Limit results
    filtered_resources = filtered_resources[:limit]
    
    return jsonify({
        "success": True,
        "resources": filtered_resources,
        "query": query,
        "resultsCount": len(filtered_resources)
    })

@app.route('/api/resources/stats', methods=['GET'])
def get_stats():
    """Get resource statistics"""
    total_resources = len(MOCK_RESOURCES)
    
    # Calculate stats by type
    by_type = {}
    for resource in MOCK_RESOURCES:
        resource_type = resource['type']
        by_type[resource_type] = by_type.get(resource_type, 0) + 1
    
    # Calculate stats by difficulty
    by_difficulty = {}
    for resource in MOCK_RESOURCES:
        difficulty = resource['difficulty']
        by_difficulty[difficulty] = by_difficulty.get(difficulty, 0) + 1
    
    # Calculate stats by domain
    by_domain = {}
    for resource in MOCK_RESOURCES:
        domain = resource['domain']
        by_domain[domain] = by_domain.get(domain, 0) + 1
    
    return jsonify({
        "success": True,
        "data": {
            "totalResources": total_resources,
            "recentlyScraped": total_resources,  # All are recent in mock data
            "byType": by_type,
            "byDifficulty": by_difficulty,
            "byDomain": by_domain
        }
    })

@app.route('/api/scraping/resources', methods=['POST'])
def scrape_resources():
    """Scrape resources for a query"""
    data = request.get_json()
    
    if not data or 'query' not in data:
        return jsonify({
            "success": False,
            "error": "Query is required"
        }), 400
    
    query = data['query']
    domain = data.get('domain')
    max_results = data.get('maxResults', 20)
    include_video = data.get('includeVideo', True)
    include_articles = data.get('includeArticles', True)
    
    # Generate mock resources
    resources = generate_mock_resources(query, max_results)
    
    return jsonify({
        "success": True,
        "message": f"Successfully scraped {len(resources)} resources",
        "data": {
            "query": query,
            "domain": domain,
            "resourcesFound": len(resources),
            "resources": resources
        }
    })

@app.route('/api/scraping/url', methods=['POST'])
def scrape_url():
    """Scrape a specific URL"""
    data = request.get_json()
    
    if not data or 'url' not in data:
        return jsonify({
            "success": False,
            "error": "URL is required"
        }), 400
    
    url = data['url']
    domain = data.get('domain')
    skill = data.get('skill')
    
    # Generate mock resource for URL
    resource = {
        "id": f"url-{int(time.time())}",
        "title": f"Resource from {url.split('//')[1].split('/')[0]}",
        "description": f"Content scraped from {url}",
        "url": url,
        "type": "Article",
        "difficulty": "Intermediate",
        "duration": "10 min",
        "domain": domain or "General",
        "skill": skill or "General",
        "source": url.split('//')[1].split('/')[0],
        "color": "#3B82F6",
        "tags": ["scraped"],
        "rating": 4.0,
        "isActive": True,
        "lastScraped": datetime.now().isoformat(),
        "metadata": {
            "mockResource": True,
            "directScrape": True,
            "scrapedAt": datetime.now().isoformat()
        }
    }
    
    return jsonify({
        "success": True,
        "message": "Successfully scraped URL",
        "data": {
            "url": url,
            "resourcesFound": 1,
            "resources": [resource]
        }
    })

@app.route('/api/scraping/sources', methods=['GET'])
def get_sources():
    """Get available scraping sources"""
    sources = [
        {
            "name": "GitHub",
            "description": "Open source repositories and projects",
            "types": ["Project", "Tutorial"],
            "active": True
        },
        {
            "name": "freeCodeCamp",
            "description": "Free coding tutorials and articles",
            "types": ["Tutorial", "Article"],
            "active": True
        },
        {
            "name": "MDN Web Docs",
            "description": "Web development documentation",
            "types": ["Documentation"],
            "active": True
        },
        {
            "name": "YouTube",
            "description": "Video tutorials and lectures",
            "types": ["Video"],
            "active": True
        },
        {
            "name": "Medium",
            "description": "Articles and blog posts",
            "types": ["Article"],
            "active": True
        }
    ]
    
    return jsonify({
        "success": True,
        "data": {"sources": sources}
    })

@app.route('/api/scraping/stats', methods=['GET'])
def get_scraping_stats():
    """Get scraping statistics"""
    return jsonify({
        "success": True,
        "data": {
            "totalResources": len(MOCK_RESOURCES),
            "recentlyScraped": len(MOCK_RESOURCES),
            "sourceStats": [
                {
                    "_id": "MockSource",
                    "count": len(MOCK_RESOURCES),
                    "lastScraped": datetime.now().isoformat()
                }
            ]
        }
    })

if __name__ == '__main__':
    print("🚀 Starting PathWise Resources Service (Python) on port 8006...")
    print("📊 Environment: development")
    print("🔗 Health check: http://localhost:8006/health")
    print("📚 API docs: http://localhost:8006/api/resources")
    print("⚡ Scraping: http://localhost:8006/api/scraping")
    print("\n✨ Ready to handle scraping requests!")
    
    app.run(host='0.0.0.0', port=8006, debug=True)
