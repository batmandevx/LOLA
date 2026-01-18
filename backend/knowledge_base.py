# Knowledge Base for Lola - Worktual Solutions & Vectone Mobile

import json
from typing import Optional
from pathlib import Path

class KnowledgeBase:
    """RAG-lite knowledge base for Lola AI Agent"""
    
    def __init__(self):
        self.worktual_data = self._load_worktual_kb()
        self.vectone_data = self._load_vectone_kb()
        self.general_telecom = self._load_telecom_kb()
    
    def _load_worktual_kb(self) -> dict:
        """Worktual Solutions knowledge"""
        return {
            "company_name": "Worktual Solutions",
            "website": "worktual.co.uk",
            "tagline": "AI-Powered Customer Experience & Process Automation",
            "services": [
                {
                    "name": "Lola (AI Agent)",
                    "description": "Advanced AI chatbot for intent analysis, lead gen, and 24/7 support. Speaks English, Hindi, Tamil.",
                    "features": ["Sentiment & Tone Analysis", "Multilingual Support", "Lead Qualification", " CRM Integration"]
                },
                {
                    "name": "Lukas (Task Bot)",
                    "description": "Automated task bot for ticketing and repetitive workflows. Deploys on WhatsApp/Web.",
                    "features": ["Instant Query Resolution", "Ticket Automation", "Workflow Triggering"]
                },
                {
                    "name": "AI Contact Centre",
                    "description": "Omnichannel support (Voice, Video, Chat) with real-time AI transcription and analytics.",
                    "features": ["Real-time Call Analytics", "Agent Assist", "Sentiment Tracking", "Omnichannel Routing"]
                },
                {
                    "name": "Customer Data Platform (CDP)",
                    "description": "Unified customer data for personalized campaigns and Customer Value Management (CVM).",
                    "features": ["360-degree Customer View", "Predictive Analytics", "Personalized Campaigns", "Churn Prediction"]
                }
            ],
            "industries": ["Telecommunications", "E-commerce", "Healthcare", "Retail", "Finance"],
            "demos": "Book a demo at worktual.in/demo",
            "office": "Worktual Solutions, Ekkaduthangal, Chennai",
            "contact": {
                "email": "hello@worktual.co.uk",
                "demo_request": "worktual.co.uk/contact"
            },
            "appointment_types": [
                {"name": "Product Demo", "duration": "30 minutes", "description": "See Worktual AI in action"},
                {"name": "Consultation", "duration": "45 minutes", "description": "Discuss your business needs"},
                {"name": "Technical Assessment", "duration": "60 minutes", "description": "Deep dive into integration requirements"}
            ]
        }
    
    def _load_vectone_kb(self) -> dict:
        """Vectone Mobile UK knowledge"""
        return {
            "company_name": "Vectone Mobile UK",
            "network": "EE (The UK's fastest network)",
            "sim_type": "Free SIM - Standard, Micro, Nano sizes",
            "contract": "No contract, no credit check - Pay As You Go",
            "key_codes": {
                "balance_check": "*2357#",
                "plan_check": "*1337#",
                "customer_service": "Dial 191 from Vectone"
            },
            "plans": [
                {
                    "name": "Starter",
                    "price": "£2.99",
                    "data": "1GB",
                    "uk_minutes": "150",
                    "uk_texts": "150",
                    "extras": "Free Vectone-to-Vectone calls"
                },
                {
                    "name": "Basic",
                    "price": "£5",
                    "data": "3GB",
                    "uk_minutes": "Unlimited",
                    "uk_texts": "Unlimited",
                    "extras": "100 international minutes included"
                },
                {
                    "name": "Standard",
                    "price": "£10",
                    "data": "10GB",
                    "uk_minutes": "Unlimited",
                    "uk_texts": "Unlimited",
                    "extras": "Low-cost international calls"
                },
                {
                    "name": "Plus",
                    "price": "£15",
                    "data": "25GB",
                    "uk_minutes": "Unlimited",
                    "uk_texts": "Unlimited",
                    "extras": "International bundles available"
                },
                {
                    "name": "Premium",
                    "price": "£25",
                    "data": "50GB",
                    "uk_minutes": "Unlimited",
                    "uk_texts": "Unlimited",
                    "extras": "Best value for heavy users"
                }
            ],
            "international_calling": {
                "feature": "Low-cost international calls from 1p/min",
                "special_packs": ["Bangladesh", "Ghana", "Nigeria", "Pakistan", "Guinea", "India"],
                "free_vectone": "Free calls and texts to other Vectone UK users"
            },
            "top_up_methods": ["Debit/Credit Card", "PayPal", "Apple Pay", "Cryptocurrency", "Retail vouchers"],
            "support": {
                "from_vectone": "322 (free)",
                "from_other": "0207 179 0134",
                "email": "support@vectonemobile.co.uk",
                "hours": "9:00 - 18:00, Monday to Sunday"
            },
            "products": [
                {"name": "Free SIM Card", "price": "£0", "description": "Get started with Vectone Mobile"},
                {"name": "International Pack - India", "price": "£5", "description": "500 minutes to India landlines"},
                {"name": "International Pack - Pakistan", "price": "£5", "description": "300 minutes to Pakistan"},
                {"name": "Data Boost 5GB", "price": "£7", "description": "Extra 5GB data add-on"}
            ]
        }
    
    def _load_telecom_kb(self) -> dict:
        """General telecom knowledge"""
        return {
            "faqs": [
                {"q": "How do I top up?", "a": "You can top up online at vectonemobile.co.uk, via the app, or at retail stores using vouchers."},
                {"q": "How do I check my balance?", "a": "Dial *100# from your Vectone phone or check in the Vectone Mobile app."},
                {"q": "Can I keep my number?", "a": "Yes! You can port your existing number to Vectone Mobile. Request a PAC code from your current provider."},
                {"q": "What network does Vectone use?", "a": "Vectone Mobile uses the EE network, giving you excellent 4G coverage across the UK."},
                {"q": "Is there a contract?", "a": "No! Vectone Mobile is completely contract-free. Top up when you want, no commitment."}
            ],
            "troubleshooting": [
                {"issue": "No signal", "solution": "Check if you're in a covered area. Restart your phone. Ensure SIM is properly inserted."},
                {"issue": "Can't make calls", "solution": "Check your balance. Dial *100# to check. Top up if needed."},
                {"issue": "Data not working", "solution": "Check APN settings. Go to Settings > Mobile Network > Access Point Names. Set APN to 'everywhere'."}
            ]
        }
    
    
    def search(self, query: str) -> str:
        """Search knowledge base and return relevant context"""
        query_lower = query.lower()
        context_parts = []
        
        # KEYWORD MATCHING - Broadened for better recall
        
        # Worktual Keywords
        worktual_keys = ["worktual", "ai service", "chatbot", "automation", "demo", "consultation", "solution", "agent"]
        if any(word in query_lower for word in worktual_keys):
            context_parts.append(f"About Worktual Solutions:\n{json.dumps(self.worktual_data, indent=2)}")
        
        # Vectone/Mobile Keywords (handling typos like 'vector')
        vectone_keys = [
            "vectone", "vector", "victone", "mobile", "phone", "sim", "plan", "price", "subscript", 
            "top up", "topup", "top-up", "recharge", "balance", "credit", "payg", "data", "gb", 
            "minutes", "text", "calling", "international", "roaming", "network", "signal", "ee"
        ]
        if any(word in query_lower for word in vectone_keys):
            context_parts.append(f"About Vectone Mobile UK:\n{json.dumps(self.vectone_data, indent=2)}")
            # Also add general telecom info if they ask about mobile stuff
            context_parts.append(f"General Telecom Info:\n{json.dumps(self.general_telecom, indent=2)}")
        
        # General Help/Support
        if any(word in query_lower for word in ["help", "support", "contact", "issue", "problem", "broken", "working"]):
            # If not already added, add support contacts
            if "vectone" not in str(context_parts).lower():
                 context_parts.append(f"Vectone Support: {json.dumps(self.vectone_data['support'], indent=2)}")
            context_parts.append(f"Worktual Contact: {json.dumps(self.worktual_data['contact'], indent=2)}")

        
        # Default fallback if nothing matches but query length is substantial
        if not context_parts and len(query) > 5:
            # Provide high-level summaries
            context_parts = [
                f"Worktual Services: {', '.join([s['name'] for s in self.worktual_data['services']])}",
                f"Vectone Plans Summary: Plans from £2.99 to £25. Network: EE. Type: PAYG.",
                f"Vectone Top-Up: Online, App, or Voucher. Balance check: *100#."
            ]
        
        return "\n\n".join(context_parts)
    
    def get_plans(self) -> list:
        """Get all Vectone plans"""
        return self.vectone_data["plans"]
    
    def get_plan_by_budget(self, max_price: float) -> list:
        """Get plans within budget"""
        return [p for p in self.vectone_data["plans"] if float(p["price"].replace("£", "")) <= max_price]
    
    def get_services(self) -> list:
        """Get all Worktual services"""
        return self.worktual_data["services"]
    
    def get_appointment_types(self) -> list:
        """Get available appointment types"""
        return self.worktual_data["appointment_types"]
    
    def get_products(self) -> list:
        """Get Vectone products"""
        return self.vectone_data["products"]
