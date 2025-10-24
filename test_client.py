#!/usr/bin/env python3
"""
Test client for CSM Speech Generation API
"""

import requests
import base64
import json
import time
import argparse
from typing import Optional

def test_health(endpoint: str) -> bool:
    """Test the health endpoint"""
    try:
        response = requests.get(f"{endpoint}/health", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed: {data}")
            return data.get('model_loaded', False)
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {str(e)}")
        return False

def test_generate_speech(endpoint: str, text: str, speaker: int = 1, max_length: int = 5000) -> Optional[dict]:
    """Test the speech generation endpoint"""
    try:
        payload = {
            "text": text,
            "speaker": speaker,
            "max_audio_length_ms": max_length
        }
        
        print(f"🎤 Generating speech for: '{text}'")
        start_time = time.time()
        
        response = requests.post(
            f"{endpoint}/generate",
            json=payload,
            timeout=60
        )
        
        end_time = time.time()
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Speech generated successfully!")
            print(f"   Duration: {data.get('duration_ms', 0):.1f}ms")
            print(f"   Sample rate: {data.get('sample_rate', 0)}Hz")
            print(f"   Response time: {end_time - start_time:.2f}s")
            print(f"   Audio size: {len(data.get('audio', ''))} characters (base64)")
            return data
        else:
            print(f"❌ Generation failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Generation error: {str(e)}")
        return None

def save_audio(audio_data: dict, filename: str = "test_output.wav"):
    """Save base64 audio to file"""
    try:
        audio_b64 = audio_data.get('audio', '')
        if not audio_b64:
            print("❌ No audio data to save")
            return False
            
        # Decode base64 audio
        audio_bytes = base64.b64decode(audio_b64)
        
        # Save to file
        with open(filename, 'wb') as f:
            f.write(audio_bytes)
            
        print(f"💾 Audio saved to: {filename}")
        return True
        
    except Exception as e:
        print(f"❌ Error saving audio: {str(e)}")
        return False

def test_with_context(endpoint: str):
    """Test speech generation with conversational context"""
    try:
        # Simulate a conversation
        context = [
            {
                "text": "Hey, how are you doing?",
                "speaker": 0
            },
            {
                "text": "I'm doing great, thanks for asking!",
                "speaker": 1
            }
        ]
        
        payload = {
            "text": "That's wonderful to hear! What have you been working on lately?",
            "speaker": 0,
            "context": context,
            "max_audio_length_ms": 8000
        }
        
        print("🎭 Testing with conversational context...")
        response = requests.post(f"{endpoint}/generate", json=payload, timeout=60)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Contextual speech generated successfully!")
            return data
        else:
            print(f"❌ Contextual generation failed: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ Contextual generation error: {str(e)}")
        return None

def main():
    parser = argparse.ArgumentParser(description="Test CSM Speech Generation API")
    parser.add_argument("--endpoint", required=True, help="API endpoint URL")
    parser.add_argument("--text", default="Hello, this is a test of the CSM speech generation model.", 
                       help="Text to convert to speech")
    parser.add_argument("--speaker", type=int, default=1, help="Speaker ID")
    parser.add_argument("--max-length", type=int, default=5000, help="Maximum audio length in ms")
    parser.add_argument("--save-audio", action="store_true", help="Save generated audio to file")
    parser.add_argument("--test-context", action="store_true", help="Test with conversational context")
    
    args = parser.parse_args()
    
    print("🚀 CSM Speech Generation API Test Client")
    print("=" * 50)
    
    # Test health endpoint
    print("\n1. Testing health endpoint...")
    if not test_health(args.endpoint):
        print("❌ Health check failed. Exiting.")
        return
    
    # Test basic generation
    print("\n2. Testing basic speech generation...")
    audio_data = test_generate_speech(
        args.endpoint, 
        args.text, 
        args.speaker, 
        args.max_length
    )
    
    if audio_data and args.save_audio:
        save_audio(audio_data, "basic_test.wav")
    
    # Test with context if requested
    if args.test_context:
        print("\n3. Testing with conversational context...")
        context_audio = test_with_context(args.endpoint)
        
        if context_audio and args.save_audio:
            save_audio(context_audio, "context_test.wav")
    
    print("\n✅ Testing completed!")

if __name__ == "__main__":
    main()
