# Lola AI Tools - Appointment Booking, Product Browsing, Payments

import json
from datetime import datetime, timedelta
from typing import Optional
import os
import random
import string
try:
    from duckduckgo_search import DDGS
    HAS_DDG = True
except ImportError:
    HAS_DDG = False

class LolaTools:
    """Agent tools for Lola to perform actions"""
    
    def __init__(self):
        # In-memory storage (would be database in production)
        self.appointments = {}
        self.user_balances = {}
        self.transactions = {}
        self.cart = {}
        self.memory_file = "memory.json"
        self.user_memory = self._load_memory()

    def _load_memory(self) -> dict:
        try:
            if os.path.exists(self.memory_file):
                with open(self.memory_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading memory: {e}")
        return {}

    def _save_memory(self):
        try:
            with open(self.memory_file, 'w') as f:
                json.dump(self.user_memory, f, indent=2)
        except Exception as e:
            print(f"Error saving memory: {e}")

    def get_memory(self) -> dict:
        return self.user_memory
    
    def get_tools_schema(self) -> list:
        """Return schema for LLM function calling"""
        return [
            {
                "name": "remember_fact",
                "description": "Remember a fact about the user for future reference",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "category": {
                            "type": "string",
                            "description": "Category via key (e.g., 'name', 'preference', 'location')"
                        },
                        "fact": {
                            "type": "string",
                            "description": "The fact to remember"
                        }
                    },
                    "required": ["category", "fact"]
                }
            },
            {
                "name": "book_appointment",
                "description": "Book an appointment with Worktual Solutions for a demo, consultation, or technical assessment",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "appointment_type": {
                            "type": "string",
                            "enum": ["Product Demo", "Consultation", "Technical Assessment"],
                            "description": "Type of appointment"
                        },
                        "date": {
                            "type": "string",
                            "description": "Date for appointment (YYYY-MM-DD format)"
                        },
                        "time": {
                            "type": "string",
                            "description": "Time for appointment (HH:MM format, 24hr)"
                        },
                        "name": {
                            "type": "string",
                            "description": "Customer's name"
                        },
                        "email": {
                            "type": "string",
                            "description": "Customer's email"
                        }
                    },
                    "required": ["appointment_type", "date", "time", "name"]
                }
            },
            {
                "name": "browse_products",
                "description": "Browse available products and plans from Vectone Mobile or Worktual Services",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "category": {
                            "type": "string",
                            "enum": ["mobile_plans", "international_packs", "data_addons", "worktual_services"],
                            "description": "Category of products to browse"
                        },
                        "max_price": {
                            "type": "number",
                            "description": "Optional maximum price filter"
                        }
                    },
                    "required": ["category"]
                }
            },
            {
                "name": "recommend_plan",
                "description": "Recommend the best Vectone Mobile plan based on user's usage needs",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "data_needed": {
                            "type": "string",
                            "enum": ["light", "moderate", "heavy"],
                            "description": "How much data user typically uses"
                        },
                        "calls_international": {
                            "type": "boolean",
                            "description": "Whether user makes international calls"
                        },
                        "budget": {
                            "type": "number",
                            "description": "Maximum monthly budget in GBP"
                        }
                    },
                    "required": ["data_needed"]
                }
            },
            {
                "name": "check_balance",
                "description": "Check the user's Vectone Mobile account balance",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "phone_number": {
                            "type": "string",
                            "description": "User's Vectone phone number"
                        }
                    },
                    "required": ["phone_number"]
                }
            },
            {
                "name": "process_payment",
                "description": "Process a payment for top-up or product purchase (simulated)",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "amount": {
                            "type": "number",
                            "description": "Amount to pay in GBP"
                        },
                        "payment_type": {
                            "type": "string",
                            "enum": ["top_up", "plan_purchase", "addon_purchase"],
                            "description": "Type of payment"
                        },
                        "phone_number": {
                            "type": "string",
                            "description": "Phone number to credit (for top-up)"
                        }
                    },
                    "required": ["amount", "payment_type"]
                }
            },
            {
                "name": "get_support_info",
                "description": "Get customer support contact information",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "company": {
                            "type": "string",
                            "enum": ["vectone", "worktual"],
                            "description": "Which company's support info"
                        }
                    },
                    "required": ["company"]
                }
            },
            {
                "name": "search_web",
                "description": "Search the internet for up-to-date information when you don't know the answer",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The search query"
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "get_weather",
                "description": "Get current weather for a location",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "location": {
                            "type": "string",
                            "description": "City name"
                        }
                    },
                    "required": ["location"]
                }
            }
        ]
    
    def execute(self, tool_name: str, params: dict) -> dict:
        """Execute a tool and return result"""
        if tool_name == "book_appointment":
            return self.book_appointment(**params)
        elif tool_name == "browse_products":
            return self.browse_products(**params)
        elif tool_name == "recommend_plan":
            return self.recommend_plan(**params)
        elif tool_name == "check_balance":
            return self.check_balance(**params)
        elif tool_name == "process_payment":
            return self.process_payment(**params)
        elif tool_name == "get_support_info":
            return self.get_support_info(**params)
        elif tool_name == "search_web":
            return self.search_web(**params)
        elif tool_name == "get_weather":
            return self.get_weather(**params)
        elif tool_name == "remember_fact":
            return self.remember_fact(**params)
        else:
            return {"error": f"Unknown tool: {tool_name}"}

    def remember_fact(self, category: str, fact: str) -> dict:
        """Store a fact about the user"""
        self.user_memory[category] = fact
        self._save_memory()
        return {
            "success": True,
            "message": f"I've remembered that your {category} is {fact}.",
            "memory_saved": True
        }
    
    def book_appointment(self, appointment_type: str, date: str, time: str, name: str, email: str = None) -> dict:
        """Book an appointment"""
        # Generate confirmation number
        confirmation = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        
        # Store appointment
        self.appointments[confirmation] = {
            "type": appointment_type,
            "date": date,
            "time": time,
            "name": name,
            "email": email,
            "status": "confirmed"
        }
        
        # Determine duration
        durations = {
            "Product Demo": "30 minutes",
            "Consultation": "45 minutes",
            "Technical Assessment": "60 minutes"
        }
        
        return {
            "success": True,
            "confirmation_number": confirmation,
            "message": f"Appointment booked successfully!",
            "details": {
                "type": appointment_type,
                "date": date,
                "time": time,
                "duration": durations.get(appointment_type, "30 minutes"),
                "name": name
            }
        }
    
    def browse_products(self, category: str, max_price: float = None) -> dict:
        """Browse products by category"""
        products = {
            "mobile_plans": [
                {"name": "Starter", "price": 2.99, "data": "1GB", "minutes": "150"},
                {"name": "Basic", "price": 5.00, "data": "3GB", "minutes": "Unlimited"},
                {"name": "Standard", "price": 10.00, "data": "10GB", "minutes": "Unlimited"},
                {"name": "Plus", "price": 15.00, "data": "25GB", "minutes": "Unlimited"},
                {"name": "Premium", "price": 25.00, "data": "50GB", "minutes": "Unlimited"}
            ],
            "international_packs": [
                {"name": "India Pack", "price": 5.00, "description": "500 mins to India landlines"},
                {"name": "Pakistan Pack", "price": 5.00, "description": "300 mins to Pakistan"},
                {"name": "Bangladesh Pack", "price": 5.00, "description": "400 mins to Bangladesh"},
                {"name": "Nigeria Pack", "price": 5.00, "description": "200 mins to Nigeria"}
            ],
            "data_addons": [
                {"name": "Data Boost 5GB", "price": 7.00, "description": "Extra 5GB data"},
                {"name": "Data Boost 10GB", "price": 12.00, "description": "Extra 10GB data"}
            ],
            "worktual_services": [
                {"name": "AI Chatbot Starter", "price": "Contact", "description": "Basic AI chatbot for customer service"},
                {"name": "Process Automation", "price": "Contact", "description": "Workflow automation solution"},
                {"name": "Enterprise AI Suite", "price": "Contact", "description": "Full AI transformation package"}
            ]
        }
        
        result = products.get(category, [])
        
        if max_price and category != "worktual_services":
            result = [p for p in result if p["price"] <= max_price]
        
        return {
            "success": True,
            "category": category,
            "products": result,
            "count": len(result)
        }
    
    def recommend_plan(self, data_needed: str, calls_international: bool = False, budget: float = None) -> dict:
        """Recommend best plan based on needs"""
        recommendations = {
            "light": {
                "plan": "Starter",
                "price": "£2.99",
                "reason": "Perfect for light users - 1GB data and 150 minutes"
            },
            "moderate": {
                "plan": "Standard",
                "price": "£10",
                "reason": "Great balance - 10GB data with unlimited calls"
            },
            "heavy": {
                "plan": "Premium",
                "price": "£25",
                "reason": "Best value for power users - 50GB data, unlimited everything"
            }
        }
        
        rec = recommendations.get(data_needed, recommendations["moderate"])
        
        if calls_international:
            rec["tip"] = "Add an International Pack for even cheaper rates to your destination!"
        
        if budget:
            if budget < 5:
                rec = recommendations["light"]
                rec["note"] = f"Fits your £{budget} budget"
            elif budget < 15:
                rec = recommendations["moderate"]
                rec["note"] = f"Fits your £{budget} budget"
        
        return {
            "success": True,
            "recommendation": rec
        }
    
    def check_balance(self, phone_number: str) -> dict:
        """Check account balance (simulated)"""
        # Simulate a balance
        balance = self.user_balances.get(phone_number, round(random.uniform(5, 50), 2))
        self.user_balances[phone_number] = balance
        
        return {
            "success": True,
            "phone_number": phone_number,
            "balance": f"£{balance:.2f}",
            "data_remaining": f"{random.randint(1, 10)}GB",
            "plan_expiry": (datetime.now() + timedelta(days=random.randint(5, 25))).strftime("%Y-%m-%d")
        }
    
    def process_payment(self, amount: float, payment_type: str, phone_number: str = None) -> dict:
        """Process payment (simulated)"""
        transaction_id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))
        
        # Update balance if top-up
        if payment_type == "top_up" and phone_number:
            current = self.user_balances.get(phone_number, 0)
            self.user_balances[phone_number] = current + amount
        
        self.transactions[transaction_id] = {
            "amount": amount,
            "type": payment_type,
            "phone": phone_number,
            "timestamp": datetime.now().isoformat(),
            "status": "completed"
        }
        
        return {
            "success": True,
            "transaction_id": transaction_id,
            "amount": f"£{amount:.2f}",
            "type": payment_type,
            "message": f"Payment of £{amount:.2f} processed successfully!",
            "note": "This is a simulated transaction for demo purposes."
        }
    
    def get_support_info(self, company: str) -> dict:
        """Get support contact info"""
        if company == "vectone":
            return {
                "success": True,
                "company": "Vectone Mobile UK",
                "phone_free": "322 (free from Vectone)",
                "phone_other": "0207 179 0134",
                "email": "support@vectonemobile.co.uk",
                "hours": "9:00 - 18:00, Monday to Sunday"
            }
        elif company == "worktual":
            return {
                "success": True,
                "company": "Worktual Solutions",
                "website": "worktual.co.uk/contact",
                "email": "hello@worktual.co.uk"
            }
        else:
            return {"success": False, "error": "Unknown company"}

    def search_web(self, query: str) -> dict:
        """Search the web using DuckDuckGo"""
        if not HAS_DDG:
            return {"success": False, "error": "Internet search unavailable (module not installed)"}
        
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=3))
            
            if not results:
                return {"success": False, "message": "No results found"}
                
            summary = "\n".join([f"- {r['title']}: {r['body']}" for r in results])
            return {
                "success": True, 
                "results": summary,
                "message": f"Found some info about {query}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_weather(self, location: str) -> dict:
        """Get weather (simulated for reliability)"""
        # In a real app, use OpenWeatherMap API
        loc_lower = location.lower()
        
        if "london" in loc_lower:
            weather = {"temp": 12, "condition": "Rainy", "desc": "Light rain and breezy"}
        elif "chennai" in loc_lower:
            weather = {"temp": 32, "condition": "Sunny", "desc": "Hot and humid"}
        elif "mumbai" in loc_lower:
            weather = {"temp": 30, "condition": "Humid", "desc": "Warm with high humidity"}
        else:
            weather = {"temp": 20, "condition": "Cloudy", "desc": "Partly cloudy"}
            
        return {
            "success": True,
            "location": location,
            "temperature": f"{weather['temp']}°C",
            "condition": weather['condition'],
            "description": weather['desc'],
            "message": f"It's {weather['condition']} and {weather['temp']}°C in {location}"
        }
