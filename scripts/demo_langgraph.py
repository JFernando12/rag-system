#!/usr/bin/env python3
"""
Example script demonstrating LangGraph endpoints.

Usage:
    python scripts/demo_langgraph.py

Make sure the server is running:
    uvicorn src.main:app --reload
"""
import asyncio
import json
from uuid import uuid4
from typing import Dict, Any

import httpx


BASE_URL = "http://localhost:8000"


async def demo_basic_langgraph():
    """Demonstrate basic LangGraph RAG workflow."""
    print("\n" + "="*80)
    print("DEMO 1: Basic LangGraph RAG Workflow")
    print("="*80)
    print("\nThis demonstrates a simple 4-node pipeline:")
    print("  embed_query → retrieve → rerank → generate")
    print()
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/api/v1/chat/query-langgraph",
            json={
                "query": "What are the main features of this system?",
                "top_k": 5,
                "temperature": 0.7,
            },
            timeout=30.0,
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Success!")
            print(f"\nAnswer: {data['answer'][:200]}...")
            print(f"\nSources found: {len(data['sources'])}")
            print(f"\nWorkflow metadata:")
            print(f"  - Type: {data['metadata']['workflow_type']}")
            print(f"  - Nodes executed: {', '.join(data['metadata']['nodes_executed'])}")
            
            if data['sources']:
                print(f"\nTop source (score: {data['sources'][0]['score']:.4f}):")
                print(f"  {data['sources'][0]['content'][:150]}...")
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text)


async def demo_conversational_langgraph():
    """Demonstrate conversational LangGraph with conditional routing."""
    print("\n" + "="*80)
    print("DEMO 2: Conversational LangGraph with Conditional Routing")
    print("="*80)
    print("\nThis demonstrates advanced features:")
    print("  - Query classification (retrieval vs conversational)")
    print("  - Conditional routing based on query type")
    print("  - Confidence checking with fallbacks")
    print("  - Multi-turn conversation context")
    print()
    
    conversation_id = str(uuid4())
    
    async with httpx.AsyncClient() as client:
        # Turn 1: Document-based question (should trigger retrieval)
        print("Turn 1: Asking about documents...")
        response1 = await client.post(
            f"{BASE_URL}/api/v1/chat/conversation-langgraph",
            json={
                "query": "According to the documentation, what is clean architecture?",
                "conversation_id": conversation_id,
                "top_k": 5,
            },
            timeout=30.0,
        )
        
        if response1.status_code == 200:
            data1 = response1.json()
            print(f"✅ Success!")
            print(f"\nAnswer: {data1['answer'][:200]}...")
            print(f"\nWorkflow metadata:")
            print(f"  - Classification: {data1['metadata'].get('classification', 'N/A')}")
            print(f"  - Needs retrieval: {data1['metadata']['needs_retrieval']}")
            print(f"  - Confidence: {data1['metadata']['confidence_score']:.2f}")
            print(f"  - Sources: {len(data1['sources'])}")
        else:
            print(f"❌ Error: {response1.status_code}")
        
        print("\n" + "-"*80)
        
        # Turn 2: Conversational follow-up
        print("\nTurn 2: Asking conversational question...")
        response2 = await client.post(
            f"{BASE_URL}/api/v1/chat/conversation-langgraph",
            json={
                "query": "Thank you, that's helpful!",
                "conversation_id": conversation_id,
                "top_k": 5,
            },
            timeout=30.0,
        )
        
        if response2.status_code == 200:
            data2 = response2.json()
            print(f"✅ Success!")
            print(f"\nAnswer: {data2['answer'][:200]}...")
            print(f"\nWorkflow metadata:")
            print(f"  - Classification: {data2['metadata'].get('classification', 'N/A')}")
            print(f"  - Needs retrieval: {data2['metadata']['needs_retrieval']}")
            print(f"  - Confidence: {data2['metadata']['confidence_score']:.2f}")
            print(f"  - Sources: {len(data2['sources'])}")
        else:
            print(f"❌ Error: {response2.status_code}")
        
        print("\n" + "-"*80)
        
        # Turn 3: Follow-up about previous context
        print("\nTurn 3: Context-dependent follow-up...")
        response3 = await client.post(
            f"{BASE_URL}/api/v1/chat/conversation-langgraph",
            json={
                "query": "Can you tell me more about that?",
                "conversation_id": conversation_id,
                "top_k": 5,
            },
            timeout=30.0,
        )
        
        if response3.status_code == 200:
            data3 = response3.json()
            print(f"✅ Success!")
            print(f"\nAnswer: {data3['answer'][:200]}...")
            print(f"\nWorkflow metadata:")
            print(f"  - Classification: {data3['metadata'].get('classification', 'N/A')}")
            print(f"  - Needs retrieval: {data3['metadata']['needs_retrieval']}")
            print(f"  - Confidence: {data3['metadata']['confidence_score']:.2f}")
            print(f"  - Sources: {len(data3['sources'])}")
            print("\n  Note: The workflow maintains context from previous turns!")
        else:
            print(f"❌ Error: {response3.status_code}")


async def demo_comparison():
    """Compare basic Use Case vs LangGraph approaches."""
    print("\n" + "="*80)
    print("DEMO 3: Comparison - Use Case vs LangGraph")
    print("="*80)
    print()
    
    query = "What is the purpose of this system?"
    
    async with httpx.AsyncClient() as client:
        # Basic Use Case approach
        print("Approach 1: Basic Use Case Pattern")
        print("-" * 40)
        response1 = await client.post(
            f"{BASE_URL}/api/v1/chat/query",
            json={"query": query, "top_k": 5},
            timeout=30.0,
        )
        
        if response1.status_code == 200:
            data1 = response1.json()
            print(f"✅ Success!")
            print(f"Answer: {data1['answer'][:150]}...")
            print(f"Sources: {len(data1['sources'])}")
            print(f"Metadata: {list(data1.get('metadata', {}).keys())}")
        else:
            print(f"❌ Error: {response1.status_code}")
        
        print("\n" + "-"*80 + "\n")
        
        # LangGraph approach
        print("Approach 2: LangGraph StateGraph Pattern")
        print("-" * 40)
        response2 = await client.post(
            f"{BASE_URL}/api/v1/chat/query-langgraph",
            json={"query": query, "top_k": 5},
            timeout=30.0,
        )
        
        if response2.status_code == 200:
            data2 = response2.json()
            print(f"✅ Success!")
            print(f"Answer: {data2['answer'][:150]}...")
            print(f"Sources: {len(data2['sources'])}")
            print(f"Metadata: {list(data2.get('metadata', {}).keys())}")
            print(f"\nAdditional LangGraph features:")
            print(f"  - Workflow type: {data2['metadata']['workflow_type']}")
            print(f"  - Nodes executed: {data2['metadata']['nodes_executed']}")
            print(f"  - Built-in state management ✓")
            print(f"  - LangSmith observability ready ✓")
        else:
            print(f"❌ Error: {response2.status_code}")


async def demo_low_confidence_fallback():
    """Demonstrate confidence checking and fallback."""
    print("\n" + "="*80)
    print("DEMO 4: Confidence Checking and Fallback")
    print("="*80)
    print("\nThis demonstrates how the workflow handles uncertain answers")
    print()
    
    conversation_id = str(uuid4())
    
    async with httpx.AsyncClient() as client:
        # Ask an ambiguous/unclear question
        response = await client.post(
            f"{BASE_URL}/api/v1/chat/conversation-langgraph",
            json={
                "query": "???",  # Very unclear query
                "conversation_id": conversation_id,
                "top_k": 5,
            },
            timeout=30.0,
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Response received!")
            print(f"\nAnswer: {data['answer'][:300]}...")
            print(f"\nWorkflow metadata:")
            print(f"  - Confidence: {data['metadata']['confidence_score']:.2f}")
            
            if data['metadata'].get('fallback_applied'):
                print(f"  - Fallback applied: Yes ✓")
                print(f"\n  The system detected low confidence and provided")
                print(f"  helpful guidance instead of a potentially incorrect answer!")
            else:
                print(f"  - Fallback applied: No")
        else:
            print(f"❌ Error: {response.status_code}")


async def main():
    """Run all demos."""
    print("\n" + "="*80)
    print("LangGraph Examples - Interactive Demo")
    print("="*80)
    print("\nThis script demonstrates the LangGraph workflow endpoints.")
    print("Make sure the server is running: uvicorn src.main:app --reload")
    print()
    
    try:
        # Check if server is running
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{BASE_URL}/health", timeout=5.0)
            if response.status_code != 200:
                print("❌ Error: Server is not responding correctly")
                return
    except Exception as e:
        print(f"❌ Error: Cannot connect to server at {BASE_URL}")
        print(f"   {str(e)}")
        print("\nPlease start the server first:")
        print("   uvicorn src.main:app --reload")
        return
    
    print("✅ Server is running!")
    
    # Run demos
    await demo_basic_langgraph()
    await demo_conversational_langgraph()
    await demo_comparison()
    await demo_low_confidence_fallback()
    
    print("\n" + "="*80)
    print("Demo completed!")
    print("="*80)
    print("\nFor more information, see: docs/LANGGRAPH_EXAMPLES.md")
    print()


if __name__ == "__main__":
    asyncio.run(main())
