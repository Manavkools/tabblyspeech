import os
import torch
import torchaudio
import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import logging
from contextlib import asynccontextmanager
import asyncio
from concurrent.futures import ThreadPoolExecutor
import base64
import io

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global model variable
generator = None
model_loaded = False

class Segment(BaseModel):
    text: str
    speaker: int
    audio: Optional[str] = None  # Base64 encoded audio

class GenerateRequest(BaseModel):
    text: str
    speaker: int
    context: Optional[List[Segment]] = None
    max_audio_length_ms: int = 10000

class GenerateResponse(BaseModel):
    audio: str  # Base64 encoded audio
    sample_rate: int
    duration_ms: float

class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    device: str

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load model on startup"""
    global generator, model_loaded
    
    try:
        logger.info("Loading CSM model...")
        
        # Import CSM model from the installed repository
        import sys
        sys.path.append('/app/csm')
        
        # Import the CSM generator
        from generator import load_csm_1b
        
        # Determine device
        if torch.cuda.is_available():
            device = "cuda"
        elif torch.backends.mps.is_available():
            device = "mps"
        else:
            device = "cpu"
        
        logger.info(f"Using device: {device}")
        
        # Load the CSM model
        generator = load_csm_1b(device=device)
        
        model_loaded = True
        logger.info(f"CSM model loaded successfully on device: {device}")
        
        # Test model with a simple inference
        try:
            with torch.no_grad():
                # Simple test to ensure model is working
                test_output = generator.generate(
                    text="Hello",
                    speaker=1,
                    context=[],
                    max_audio_length_ms=1000
                )
            logger.info("Model test inference successful")
        except Exception as test_e:
            logger.warning(f"Model test inference failed: {test_e}")
        
    except Exception as e:
        logger.error(f"Failed to load model: {str(e)}")
        model_loaded = False
    
    yield
    
    # Cleanup on shutdown
    if generator is not None:
        del generator
        torch.cuda.empty_cache()

app = FastAPI(
    title="CSM Speech Generation API",
    description="Serverless API for Sesame CSM conversational speech generation",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy" if model_loaded else "unhealthy",
        model_loaded=model_loaded,
        device=str(next(generator.parameters()).device) if model_loaded else "unknown"
    )

def load_audio_from_base64(audio_b64: str, sample_rate: int = 24000) -> torch.Tensor:
    """Load audio from base64 string"""
    try:
        audio_bytes = base64.b64decode(audio_b64)
        audio_io = io.BytesIO(audio_bytes)
        
        # Load audio using torchaudio
        audio_tensor, orig_sample_rate = torchaudio.load(audio_io)
        
        # Resample if necessary
        if orig_sample_rate != sample_rate:
            audio_tensor = torchaudio.functional.resample(
                audio_tensor.squeeze(0), 
                orig_freq=orig_sample_rate, 
                new_freq=sample_rate
            )
        else:
            audio_tensor = audio_tensor.squeeze(0)
            
        return audio_tensor
    except Exception as e:
        logger.error(f"Error loading audio from base64: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Invalid audio data: {str(e)}")

def generate_speech_sync(text: str, speaker: int, context_segments: List[Segment], max_audio_length_ms: int) -> torch.Tensor:
    """Synchronous speech generation"""
    try:
        # Convert context segments to the format expected by the CSM model
        from generator import Segment as CSMSegment
        
        segments = []
        for segment in context_segments:
            audio_tensor = None
            if segment.audio:
                audio_tensor = load_audio_from_base64(segment.audio)
            
            # Create CSM Segment object
            csm_segment = CSMSegment(
                text=segment.text,
                speaker=segment.speaker,
                audio=audio_tensor
            )
            segments.append(csm_segment)
        
        # Generate speech using the CSM model
        with torch.no_grad():
            audio = generator.generate(
                text=text,
                speaker=speaker,
                context=segments,
                max_audio_length_ms=max_audio_length_ms
            )
        
        return audio
        
    except Exception as e:
        logger.error(f"Error generating speech: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Speech generation failed: {str(e)}")

@app.post("/generate", response_model=GenerateResponse)
async def generate_speech(request: GenerateRequest):
    """Generate speech from text with optional context"""
    if not model_loaded:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        # Run generation in thread pool to avoid blocking
        with ThreadPoolExecutor() as executor:
            loop = asyncio.get_event_loop()
            audio_tensor = await loop.run_in_executor(
                executor,
                generate_speech_sync,
                request.text,
                request.speaker,
                request.context or [],
                request.max_audio_length_ms
            )
        
        # Convert audio tensor to base64
        audio_np = audio_tensor.cpu().numpy()
        
        # Get sample rate from the generator
        sample_rate = generator.sample_rate
        
        # Convert to bytes and encode as base64
        audio_bytes = (audio_np * 32767).astype(np.int16).tobytes()
        audio_b64 = base64.b64encode(audio_bytes).decode('utf-8')
        
        # Calculate duration
        duration_ms = len(audio_np) / sample_rate * 1000
        
        return GenerateResponse(
            audio=audio_b64,
            sample_rate=sample_rate,
            duration_ms=duration_ms
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in generate_speech: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "CSM Speech Generation API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "generate": "/generate",
            "docs": "/docs"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
