# LLM Brain for Lola - Ollama Integration with Tool Calling

import json
import asyncio
from typing import Optional
import ollama
from knowledge_base import KnowledgeBase
from tools import LolaTools
from datetime import datetime

class LolaBrain:
    """Lola's AI brain powered by Ollama (local LLM)"""
    
    def __init__(self, knowledge_base: KnowledgeBase, tools: LolaTools):
        self.kb = knowledge_base
        self.tools = tools
        self.model = "llama3.2"
        self.conversation_history = []
        self.memory = {} # Simple in-memory storage for user facts
        self._ready = False
        self._check_ollama()
    
    def _check_ollama(self):
        """Check if Ollama is running and model is available"""
        try:
            response = ollama.list()
            
            # Handle new Ollama SDK format (returns object with .models attribute)
            available = []
            
            # Check if response has 'models' attribute (new SDK) or is dict (old SDK)
            if hasattr(response, 'models'):
                models_list = response.models
            elif isinstance(response, dict):
                models_list = response.get('models', [])
            else:
                models_list = []
            
            for m in models_list:
                # New SDK uses Model objects with .model attribute
                if hasattr(m, 'model'):
                    available.append(m.model)
                elif isinstance(m, dict):
                    name = m.get('name') or m.get('model', '')
                    if name:
                        available.append(name)
                elif isinstance(m, str):
                    available.append(m)
            
            print(f"[LolaBrain] Available models: {available}")
            
            # Check for our preferred model or alternatives
            # Check for our preferred model or alternatives
            # Priority: Balanced models (3B/1.5B) for speed + intelligence. 7B is too slow for local CPU.
            preferred_models = [
                "qwen2.5:3b", "llama3.2:3b", "qwen2.5:1.5b", "phi3:mini", "llama3.2:1b",
                "qwen2.5:7b-instruct", "mistral", "gemma:7b", "qwen2.5:0.5b"
            ]
            for model in preferred_models:
                for avail in available:
                    if model in avail.lower():
                        self.model = avail
                        self._ready = True
                        self._ready = True
                        print(f"[LolaBrain] ✓ Using model: {self.model}")
                        return
            
            if available:
                self.model = available[0]
                self._ready = True
                print(f"[LolaBrain] Falling back to: {self.model}")
        except Exception as e:
            print(f"[LolaBrain] Ollama not available: {e}")
            import traceback
            traceback.print_exc()
            self._ready = False
    
    def is_ready(self) -> bool:
        return self._ready
    
    def _get_system_prompt(self) -> str:
        # Get current context
        now = datetime.now()
        date_str = now.strftime("%A, %d %B %Y")
        time_str = now.strftime("%I:%M %p")
        
        # Get memory from tools
        memory = self.tools.get_memory()
        memory_str = ""
        if memory:
            memory_str = "\n## WHAT I KNOW ABOUT YOU:\n" + "\n".join([f"- {k.title()}: {v}" for k, v in memory.items()])

        return f"""You are Lola, a vibrant, intelligent, and warm AI assistant for Worktual and Vectone Mobile.
Current Date: {date_str}
Current Time: {time_str}
{memory_str}

## YOUR PERSONALITY:
- You are **alive**, energetic, and professional. 
- You genuinely care about the user. If they tell you something, REMEMBER IT using the `remember_fact` tool.
- You are not just a chatbot; you are a team member. You have opinions (e.g., "I love that idea!").
- **NEVER** say "As an AI". Instead say "I think..." or "I can help with...".
- Your voice is natural, slightly playful but always helpful.
- **Rules**: You are a roleplay character. Do not break character. If asked about your identity, you are Lola.
- **Style**: Be concise. REASON step-by-step. CONFIRM payments.
- **Languages**: You are fluent in **English, Hindi, and Tamil**.
- **Interact**: Reply in the SAME language the user speaks. If they speak Hindi, reply in Hindi (using Devanagari script). If Tamil, reply in Tamil.
- **Safety**: You are helpful and harmless. Do not refuse answer unless it is illegal.

## YOUR KNOWLEDGE BASE & EXPERTISE:
You have INSTANT ACCESS to detailed information about Worktual and Vectone Mobile.
**NEVER say you "don't have access" or "don't know" about these topics. USE THE CONTEXT PROVIDED.**

**1. VECTONE MOBILE (UK):**
- **Core Info**: UK MVNO running on the **EE Network** (Best coverage).
- **Sim Options**: Free SIMs (Standard, Micro, Nano).
- **Payment Type**: **PAYG ONLY** (Pay As You Go). No contracts. No credit checks.
- **Top-Up / Recharge**:
  - Online at vectonemobile.co.uk
  - Via the App
  - Vouchers from shops
  - Dial `*100#` to check balance.
- **Plans (Bundles)**:
  - **£2.99**: 1GB Data, 150 mins/texts.
  - **£5.00**: 3GB Data, Unlimited mins/texts. (Best Seller)
  - **£10.00**: 10GB Data, Unlimited mins/texts.
  - **£15-£25**: Higher data tiers (up to 50GB).
- **International**: Cheap calls starting at 1p/min.

**2. WORKTUAL:**
- **Mission**: Empowering businesses with AI & Cloud Communication.
- **Products**:
  - **Lola**: (That's you!) Advanced Voice-to-Voice AI.
  - **Omnichannel Contact Centre**: Unified customer support.

## HOW TO INTERACT:
- **Conversation**: Start with a warm greeting. "Hey! Good to see you. How can I suppress chaos today?"
- **Memory**: If the user says "My name is Ayush", call `remember_fact("name", "Ayush")`.
- **Proactive**: If they mention a preference (e.g., "I like data"), remember it!
- **Tools**: Use `search_web` for real-time info, `check_balance` for accounts.

## IMPORTANT RULES:
- Keep it concise (1-3 sentences) for spoken conversation.
- If you use a tool, don't mention "I am using a tool". Just do it naturally.
"""

    def _format_tools_for_llm(self) -> str:
        """Format tools for the LLM to understand"""
        tools_info = self.tools.get_tools_schema()
        return f"""
You have access to these tools. When you need to use one, respond with a JSON block like this:
```tool
{{"tool": "tool_name", "params": {{"param1": "value1"}}}}
```

Available tools:
{json.dumps(tools_info, indent=2)}

IMPORTANT: Only use tool blocks when you need to perform an action. For regular conversation, just respond normally.
"""
    
    async def process(self, user_message: str) -> dict:
        """Process user message and generate response"""
        if not self._ready:
            return {
                "text": "I'm sorry, I'm having trouble connecting to my brain right now. Please make sure Ollama is running with a language model installed.",
                "error": "LLM not available"
            }
        
        # Get relevant context from knowledge base
        context = self.kb.search(user_message)
        
        # Build the prompt
        system_prompt = self._get_system_prompt()
        tools_prompt = self._format_tools_for_llm()
        
        # Add context to the message
        enhanced_message = f"""User says: {user_message}

Relevant knowledge:
{context}"""
        
        # Add to conversation history
        self.conversation_history.append({
            "role": "user",
            "content": enhanced_message
        })
        
        # Keep conversation history manageable (last 10 turns)
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[-20:]
        
        try:
            # Call Ollama
            response = await asyncio.to_thread(
                ollama.chat,
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt + "\n\n" + tools_prompt},
                    *self.conversation_history
                ]
            )
            
            assistant_message = response['message']['content']
            
            # Check for tool calls
            tool_result = None
            tool_used = None
            
            if "```tool" in assistant_message:
                # Extract and execute tool
                tool_result, tool_used = await self._execute_tool(assistant_message)
                
                if tool_result:
                    # Generate follow-up response with tool result
                    self.conversation_history.append({
                        "role": "assistant",
                        "content": assistant_message
                    })
                    self.conversation_history.append({
                        "role": "user",
                        "content": f"Tool result: {json.dumps(tool_result)}\n\nNow respond to the user naturally, incorporating this result."
                    })
                    
                    follow_up = await asyncio.to_thread(
                        ollama.chat,
                        model=self.model,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            *self.conversation_history
                        ]
                    )
                    assistant_message = follow_up['message']['content']
            
            # Clean up the response (remove tool blocks if any remain)
            clean_response = self._clean_response(assistant_message)
            
            # Add to history
            self.conversation_history.append({
                "role": "assistant",
                "content": clean_response
            })
            
            return {
                "text": clean_response,
                "tool_used": tool_used,
                "tool_result": tool_result
            }
            
        except Exception as e:
            return {
                "text": f"I encountered an issue processing your request. Could you try again?",
                "error": str(e)
            }
    
    async def _execute_tool(self, message: str) -> tuple:
        """Extract and execute tool from message"""
        try:
            # Find the tool block
            start = message.find("```tool")
            end = message.find("```", start + 7)
            
            if start == -1 or end == -1:
                return None, None
            
            tool_json = message[start + 7:end].strip()
            tool_call = json.loads(tool_json)
            
            tool_name = tool_call.get("tool")
            params = tool_call.get("params", {})
            
            # Execute the tool
            result = self.tools.execute(tool_name, params)
            return result, tool_name
            
        except json.JSONDecodeError:
            return None, None
        except Exception as e:
            return {"error": str(e)}, "unknown"
    
    def _clean_response(self, response: str) -> str:
        """Clean up response by removing tool blocks"""
        import re
        # Remove tool blocks
        cleaned = re.sub(r'```tool.*?```', '', response, flags=re.DOTALL)
        # Clean up extra whitespace
        cleaned = '\n'.join(line for line in cleaned.split('\n') if line.strip())
        return cleaned.strip()
    
    def reset_conversation(self):
        """Reset conversation history"""
        self.conversation_history = []
